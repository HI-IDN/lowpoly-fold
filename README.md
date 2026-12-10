# lowpoly-fold

Folds a low poly papercraft template, traced by [lowpoly-trace](https://github.com/HI-IDN/lowpoly-trace), back into its 3D model: every glue pair is closed and its gap reported (a check on the trace in 3D), with a local 3D viewer, the build order and a head fit for masks.

```sh
make install   # pip install -e .; pulls lowpoly-trace from GitHub
make example   # trace lowpoly-trace's synthetic example (TRACE=path to a lowpoly-trace clone)
make           # fold it: example/fold3d.obj, fold3d.json and the glue tables
make view      # the folded model beside the pattern, on localhost
lowpoly-fold   # one command, one subcommand per stage
```

Docs: <https://hi-idn.github.io/lowpoly-fold/> (built from `docs/`). Re-cutting a template from the folded model is in [lowpoly-unfold](https://github.com/HI-IDN/lowpoly-unfold).

This repository was split out of `lowpoly-pdf2svg` (December 2026), with its git history.

## Licence

Code: [MIT](LICENSE). Docs: [CC BY 4.0](LICENSE-docs). The head mesh in `assets/head/` is the MakeHuman base mesh (CC0).

## Credit

Developed on the Bowser papercraft mask by Remy Del Toro (© 2017), free for personal use; this repository does not include the template. The render below is our own fold-up of the traced pieces.

![Our 3D reconstruction of the Bowser mask, folded from the traced pieces](assets/bowser-mask-render.png)
