# Cloud Repository Scope

This repository tracks the maintainable parts of the local PV recreation workspace:

- project documentation and workflow notes;
- Blender and Python source scripts;
- TypeScript, JavaScript, HTML and CSS source;
- camera, timing, audit and review data;
- small text-based project metadata;
- the review images bundled with `RhineLabUI-Workflow`.

The following local artifacts are intentionally not committed:

- original videos, final videos, chapter videos and `.m4s` downloads;
- `.blend` and other packed binary scene files;
- frame-by-frame PNG/JPEG/EXR outputs;
- audio masters and extracted sound files;
- Python binary environments, caches and generated build directories.

The local workspace is about 19 GB, including several gigabytes of media and packed Blender scenes. GitHub rejects ordinary files over 100 MB, and uploading all local binaries through Git LFS would require storage and bandwidth quota that has not been confirmed. The excluded files remain available in the local workspace and are referenced by the project documentation where needed.

The upstream snapshots inside `RhineLabUI` and `RhineLabUI-Workflow` are copied into this repository as ordinary tracked files. Their nested `.git` metadata is not part of this repository.
