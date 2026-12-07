# Third-party notices

## Design reference

The website's design review follows the signs list and passes of Unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), licensed under CC BY 4.0, read at commit 620163e. No Unslop text or code is copied into the site; the review in website/UNSLOP_REVIEW.md applies its checklist.

## Build tools

- Vite 7.3.8, MIT license, builds website/dist. The built script contains Vite's small module preload helper.
- TypeScript 5.9.3, Apache License 2.0, used only to type-check website/src.

## Analysis code

- scikit-learn 1.9.1 (LocalOutlierFactor), BSD 3-Clause license, installed unchanged from its released wheel into environment/.venv.
- numpy 2.3.5, BSD 3-Clause license (its LICENSE.txt also carries the notices of bundled components), installed unchanged from its released wheel.
- scipy 1.18.1, BSD 3-Clause license (its LICENSE.txt also carries the notices of bundled components), installed unchanged from its released wheel.
- pytest 9.0.2, MIT license, used only to run tests/.

None of these packages is redistributed in this folder: environment/.venv and website/node_modules are rebuilt from the lockfiles.
