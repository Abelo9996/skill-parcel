"""Compatibility entry point for the former skill-parcel name."""
from skill_unbox import *  # Preserve the original public module exports.

if __name__ == "__main__":
    raise SystemExit(main())
