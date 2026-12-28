//! Typestate state machine, `#[repr(transparent)]` newtype, and panic-safe `extern "C"` FFI.

use std::marker::PhantomData;
use std::panic::{catch_unwind, AssertUnwindSafe};

/// Validated non-zero TCP/UDP port with identical ABI layout to `u16`.
#[repr(transparent)]
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub struct NonZeroPort(u16);

impl NonZeroPort {
    /// Construct a `NonZeroPort`, returning `None` for port `0`.
    #[must_use]
    pub const fn new(port: u16) -> Option<Self> {
        if port == 0 {
            None
        } else {
            Some(Self(port))
        }
    }

    /// Return the underlying `u16` port number.
    #[must_use]
    pub const fn get(self) -> u16 {
        self.0
    }
}

/// Typestate marker: channel has not yet bound a validated endpoint.
pub struct Disconnected;

/// Typestate marker: channel is connected and can transmit payloads.
pub struct Connected;

/// Typestate marker: channel has been cleanly drained and closed.
pub struct Drained;

/// Compile-time checked protocol channel using zero-sized typestate markers.
#[derive(Debug)]
pub struct Channel<State> {
    port: NonZeroPort,
    sent_bytes: usize,
    _state: PhantomData<State>,
}

impl Channel<Disconnected> {
    /// Create a new disconnected channel for a validated `NonZeroPort`.
    #[must_use]
    pub const fn new(port: NonZeroPort) -> Self {
        Self {
            port,
            sent_bytes: 0,
            _state: PhantomData,
        }
    }

    /// Transition `Disconnected` -> `Connected`.
    #[must_use]
    pub const fn connect(self) -> Channel<Connected> {
        Channel {
            port: self.port,
            sent_bytes: self.sent_bytes,
            _state: PhantomData,
        }
    }
}

impl Channel<Connected> {
    /// Transmit a non-empty payload while in the `Connected` state.
    pub fn send(&mut self, payload: &[u8]) -> Result<usize, &'static str> {
        if payload.is_empty() {
            return Err("payload must not be empty");
        }
        self.sent_bytes += payload.len();
        Ok(payload.len())
    }

    /// Transition `Connected` -> `Drained`.
    #[must_use]
    pub const fn drain(self) -> Channel<Drained> {
        Channel {
            port: self.port,
            sent_bytes: self.sent_bytes,
            _state: PhantomData,
        }
    }
}

impl Channel<Drained> {
    /// Inspect total bytes transmitted before draining.
    #[must_use]
    pub const fn total_sent_bytes(&self) -> usize {
        self.sent_bytes
    }

    /// Return the port used by this channel.
    #[must_use]
    pub const fn port(&self) -> NonZeroPort {
        self.port
    }
}

/// Panic-safe C-ABI boundary check for a `u16` port and byte count.
///
/// Returns:
/// - `0` if `port` is valid (`!= 0`) and `byte_len > 0`
/// - `-1` if validation fails
/// - `-2` if an unexpected Rust panic was caught at the FFI boundary
#[no_mangle]
pub extern "C" fn tqr_check_port_u16(port: u16, byte_len: usize) -> i32 {
    let result = catch_unwind(AssertUnwindSafe(|| {
        let Some(valid_port) = NonZeroPort::new(port) else {
            return -1;
        };
        let mut ch = Channel::new(valid_port).connect();
        let probe = vec![b'x'; byte_len.min(1024)];
        match ch.send(&probe) {
            Ok(_) => {
                let drained = ch.drain();
                if drained.port().get() == port {
                    0
                } else {
                    -1
                }
            }
            Err(_) => -1,
        }
    }));

    result.unwrap_or(-2)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::mem::{align_of, size_of};

    #[test]
    fn repr_transparent_matches_u16_layout() {
        assert_eq!(size_of::<NonZeroPort>(), size_of::<u16>());
        assert_eq!(align_of::<NonZeroPort>(), align_of::<u16>());
        assert!(NonZeroPort::new(0).is_none());
        assert_eq!(NonZeroPort::new(8443).map(NonZeroPort::get), Some(8443));
    }

    #[test]
    fn typestate_lifecycle_tracks_bytes() {
        let port = NonZeroPort::new(9000).expect("non-zero port");
        let mut connected = Channel::new(port).connect();
        assert_eq!(connected.send(b"hello"), Ok(5));
        assert_eq!(connected.send(b""), Err("payload must not be empty"));
        let drained = connected.drain();
        assert_eq!(drained.total_sent_bytes(), 5);
        assert_eq!(drained.port().get(), 9000);
    }

    #[test]
    fn ffi_boundary_is_panic_safe_and_validates() {
        assert_eq!(tqr_check_port_u16(0, 16), -1);
        assert_eq!(tqr_check_port_u16(8080, 0), -1);
        assert_eq!(tqr_check_port_u16(8080, 12), 0);
    }
}
