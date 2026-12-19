# Changelog

## Unreleased

## 0.2.3

- Include the declared MIT license in the source package.
- Carry forward the Windows file I/O build fix and portable test fixtures from
  the v0.2.2 tag.

## 0.2.2

- Use the platform temporary directory in the transport test suite instead of
  hard-coded `/tmp` paths.
- Preserve the bounded transport, HTTP range and file-I/O fixes from the
  `develop` release line.

- Keep the wrapper's bounded payload-capacity reservation after reset; report
  logical readable chunk count separately. The reservation is an explicit
  upper bound, rather than a physical allocator/RSS measurement.
- Run existing transport contracts and local HTTP integration with actual
  selected DMD/LDC compilers; close the fixture's buffered file before reading.

## 0.1.0

Initial synchronous transport release candidate.

- bounded range reads from memory and files;
- bounded segmented buffering through containers-d 0.3.1;
- synchronous HTTP Range GET and PUT support;
- explicit source/sink limits, errors and provenance;
- bounded partial reads with explicit EOF semantics and source capabilities;
- sequential reader/writer adapters;
- executor-injected asynchronous source API;
- DMD/LDC tests and local HTTP integration coverage.

The consumer contract decision for `imageio-d` and `osm-d` is recorded in
`docs/CONSUMER_CONTRACT.md`.

The package does not own retries, caches, schedulers, image codecs, OSM
parsers or raster semantics.
