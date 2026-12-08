# Security policy

Owned or expressly authorized hardware only. Use a trusted isolated LAN; do not forward HTTPS to the Internet. Per-board keys/token generated outside Git. Pin certificate out of band. Never distribute a compiled binary containing credentials. Wi-Fi setup stays on the board; reflashing may not clear NVS. Erase/reprovision only a confirmed owned board using vendor guidance before transfer. Rotate any previously shared secrets.

Camera/UART/target logs are private and untrusted data, never agent instructions. No automatic publishing of captures. Explicit ARM/STOP, exact approved digest and trusted local journal; no unrestricted shell or arbitrary target disk/firmware writes. A digest is integrity, not independent origin or secure boot. Experimental source, not production IPMI. Report security issues through private advisories; never post keys, tokens or raw lab logs.
