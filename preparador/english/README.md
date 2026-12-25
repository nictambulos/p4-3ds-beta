# English builder

Python 3 front end for the native preparer. Use your own US Persona 4 PS2 ISO (SLUS-21782).

```sh
python3 preparador/english/p4_builder.py /path/to/game.iso --output /path/to/destination
python3 preparador/english/p4_builder.py /path/to/game.iso --ftp 192.168.1.50 --port 5000 --user anonymous
```

Use `--ftps HOST` for explicit TLS with certificate verification. Plain FTP is unencrypted; use a trusted local network. The builder stages files on the PC before uploading, so allow about 4 GB free. Existing remote files are protected unless `--overwrite` is supplied. `--send-3dsx-only` uploads only the executable; the four CVMs must already be on the 3DS. Native diagnostic messages may be in Spanish. See `--help` for options.
