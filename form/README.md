# Record builder (prototype)

A form for writing a version 2 record, built in the browser from
`../shapes/evrepo-core-shapes.ttl`. See `../docs/record-builder.md`.

It needs one bundled script, `vendor.js`, holding the Turtle parser (N3) and
the SHACL validator (shacl-engine). Build it once:

```bash
npm install
```

```bash
npm run build
```

Then serve the repository root and open `/form/`:

```bash
python -m http.server --directory .. 8000
```

`index.html` is the whole application. `vendor.js` is not committed.
