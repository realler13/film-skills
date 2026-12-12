# three.js r187, vendored

`three.module.js` and `three.core.js` of three@0.187.0 (`/npm/three@0.187.0/build/`), minified by jsDelivr as
the header of each file says, saved under these names (copied from film 7's blockout on 30 Nov 2026). MIT licence, copyright the three.js authors (the licence header is kept in each file).

`SHA256SUMS` pins both files. `build_page.py` checks them before embedding and stops on a mismatch:

```bash
sha256sum -c SHA256SUMS
```

Never edit these files. A new version goes in a new folder (`three-0.<n>.0/`) with its own sums, and the import
lines in `blockout.js`, `review/app.js` and the loader in `build_page.py` change with it.
