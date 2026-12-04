# Build the SOLE DISTRICT shoe website with PRIMORA

This is a first working website-builder example for PRIMORA Web Document IR v1. It produces a three-page static website using the current `pri build-web` command.

> Current limitation: this example is JSON Web Document IR, not the future `.pri` website grammar. The website-specific `.pri` syntax and visual editor are still under development.

## 1. Requirements

- Python 3.10 or newer
- pip
- Internet access
- Git is recommended but not required for installing from the command below

Check Python:

```bash
python --version
```

On some macOS/Linux installations, use `python3` instead of `python`.

## 2. Install PRIMORA

```bash
python -m pip install --upgrade pip
python -m pip install "git+https://github.com/lx-obsidian-labs/PRIMORA.git"
```

Check that the CLI is available:

```bash
pri --version
pri --help
```

If the shell cannot find `pri`, reopen the terminal. If it remains unavailable, add the Python Scripts directory to PATH or use the local-checkout method in the repository's INSTALLATION.md.

## 3. Create your project folder

Create a folder named `sole-district`. Copy `shoe-store.web.json` from this example into that folder.

Expected structure:

```text
sole-district/
  shoe-store.web.json
  public-assets/
  dist/
```

The `public-assets` folder is optional until you add product photography. The current sample intentionally builds without external image dependencies.

## 4. Build the website

Open a terminal in the `sole-district` folder and run:

```bash
pri build-web shoe-store.web.json --out dist
```

A successful build reports the number of pages and generated files. The output should include:

```text
dist/
  index.html
  shop/
    index.html
  contact/
    index.html
  styles.css
  sitemap.xml
  robots.txt
  build-manifest.json
```

## 5. Preview it locally

Open `dist/index.html` in a browser. You can also start a simple local HTTP server from the project folder:

```bash
python -m http.server 8000 --directory dist
```

Then visit `http://localhost:8000`.

Stop the local server with Ctrl+C.

## 6. Personalise the store

Open `shoe-store.web.json` in a code editor such as VS Code.

Update these details:

1. Replace `SOLE DISTRICT` with your actual shoe-store name.
2. Replace the hero heading and introduction with your brand message.
3. Replace the three sample products with real shoe names and descriptions.
4. Confirm every price, currency and stock claim before publishing.
5. Replace `hello@example.com` with your actual customer-service email.
6. Adjust the theme colours under `site.theme.colors`.
7. Add your real product photography using the asset workflow below.

The sample prices and product names are placeholders for demonstration, not real offers.

## 7. Add product photographs

Create an asset folder such as:

```text
public-assets/
  shoes/
    district-runner.webp
    street-low.webp
    court-classic.webp
```

Add an asset manifest file named `assets.json`:

```json
{
  "district-runner": "shoes/district-runner.webp",
  "street-low": "shoes/street-low.webp",
  "court-classic": "shoes/court-classic.webp"
}
```

To display an image, add an Image block to a page's `blocks` array. For example:

```json
{
  "kind": "Image",
  "asset": "district-runner",
  "alt": "Black and white District Runner sneaker, side view",
  "decorative": false,
  "width": 1200,
  "height": 900
}
```

Then rebuild with the asset directory and manifest:

```bash
pri build-web shoe-store.web.json --out dist --assets-dir public-assets --asset-manifest assets.json
```

Use descriptive alternative text for product photographs. The image asset IDs in the page JSON must match IDs in `assets.json`.

## 8. Make changes and rebuild

Every time you edit the JSON or replace product images, run the build command again:

```bash
pri build-web shoe-store.web.json --out dist
```

If you use assets, include the two asset options shown in Step 7.

## 9. Publish later

The `dist` folder is the static website output. It can be deployed to a static host such as Cloudflare Pages after you have checked every page, link, product detail, price, contact address and image.

## What this first version does not do

- It does not process payments or orders.
- It does not provide a shopping cart, stock database or customer accounts.
- It does not submit contact forms to a server.
- It does not yet author the site in native `.pri` syntax.
- It does not include the visual drag-and-drop editor.

Those require additional platform features and should be added as separate, tested milestones. Do not publish sample prices, sample products or the example email as if they were real store information.


## 10. Use the expanded content components

The Web Document IR v1 renderer now supports four additional content blocks:

### Quote

```json
{
  "kind": "Quote",
  "text": "The right pair changes how you move through the day.",
  "citation": "SOLE DISTRICT"
}
```

### List

```json
{
  "kind": "List",
  "ordered": false,
  "items": ["Everyday comfort", "Street-ready style", "Selected sizes"]
}
```

Set `ordered` to `true` for a numbered list. Omit it or set it to `false` for bullets.

### Badge

```json
{
  "kind": "Badge",
  "label": "New arrival",
  "variant": "success"
}
```

Supported variants: `neutral`, `success`, `warning`, and `info`.

### Divider

```json
{ "kind": "Divider" }
```

These blocks are validated by both the Python and JavaScript IR validators and rendered as semantic HTML with responsive theme-aware styling.
