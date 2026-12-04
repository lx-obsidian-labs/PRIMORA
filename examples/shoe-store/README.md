# Build SOLE DISTRICT with native PRIMORA

This project demonstrates the first native declarative website subset in PRIMORA Website AST v2. You write the site in `.pri`; PRIMORA parses it, lowers it to Web Document IR v1, validates it and renders a multi-page static website.

## 1. Requirements

- Python 3.10 or newer
- pip
- Internet access
- A terminal (PowerShell, Command Prompt, macOS Terminal or Linux shell)
- A code editor such as VS Code (recommended)

Check Python:

```bash
python --version
```

If your system uses `python3`, substitute that command for `python` below.

## 2. Install PRIMORA

```bash
python -m pip install --upgrade pip
python -m pip install "git+https://github.com/lx-obsidian-labs/PRIMORA.git"
```

Verify:

```bash
pri --version
pri --help
```

If the terminal cannot find `pri`, reopen it. If it is still not found, add your Python Scripts directory to PATH. The repository's `INSTALLATION.md` explains the local-checkout installation route.

## 3. Download the native project

Download [sole-district.pri](./sole-district.pri) from this folder in the repository. Create a folder on your computer named `sole-district` and save the file inside it.

```text
sole-district/
  sole-district.pri
```

Open a terminal in that folder.

## 4. Check the source

Run:

```bash
pri check sole-district.pri
```

Expected result:

```text
OK: sole-district.pri is valid PRIMORA Website AST v2 syntax.
```

If a line is malformed, PRIMORA reports the source line and a short explanation.

## 5. Build the website

Run:

```bash
pri build-web sole-district.pri --out dist
```

PRIMORA should report that it parsed Website AST v2, lowered it to Web Document IR v1, and generated three pages.

Expected output structure:

```text
dist/
  index.html
  styles.css
  shop/
    index.html
  contact/
    index.html
  sitemap.xml
  robots.txt
  build-manifest.json
```

## 6. Preview the website locally

Run a local HTTP server:

```bash
python -m http.server 8000 --directory dist
```

Open `http://localhost:8000` in your browser. Test the Home, Shop and Contact navigation.

Stop the server with Ctrl+C.

## 7. Understand and edit the .pri file

Open `sole-district.pri` in your editor. Here is the basic structure:

```pri
site "My Shoe Store"
    theme "streetwear"
        color primary "#D6FF3F"
    end

    page "Home" at "/"
        header "My Shoe Store"
            nav "Main navigation"
                link "Home" to "/"
                link "Shop" to "/shop"
            end
        end

        section "Hero"
            container wide
                heading 1 "STEP INTO YOUR STYLE."
                text "A short introduction to your shoe store."
                button "Shop now" to "/shop"
            end
        end
    end
end
```

Key rules:

- Every `site`, `theme`, `page`, `header`, `nav`, `section`, `container`, `grid`, `card` and `footer` block must close with `end`.
- Use double quotes around text.
- A page route starts with a slash, such as `"/shop"`.
- A theme can be `streetwear`, `minimal` or `studio`.
- Use `color token "#HEX"` inside a theme to override a colour.
- Use `heading 1` through `heading 6` for semantic headings.
- Use `grid min 16rem` for a responsive card grid.
- Use `button "Label" to "/route"` for a call to action.

## 8. Add product photographs

Create this folder:

```text
public-assets/
  shoes/
    district-runner.webp
```

Create `assets.json`:

```json
{
  "district-runner": "shoes/district-runner.webp"
}
```

Add this line inside a page section/container:

```pri
image district-runner alt "Black and white District Runner sneaker photographed from the side"
```

Build with the asset folder and manifest:

```bash
pri build-web sole-district.pri --out dist --assets-dir public-assets --asset-manifest assets.json
```

The asset ID in the `.pri` source must exactly match the key in `assets.json`. Use real, licensed product photographs and descriptive alt text. Do not use a customer's image without permission.


## Reuse headers and footers with components

The example defines `StoreHeader` and `StoreFooter` once at site level, then inserts them into each page. This keeps navigation and footer content consistent.

Define a component with named properties:

```pri
component "StoreHeader" (brand, home_route, shop_route)
    header "{{brand}}"
        nav
            link "Home" to "{{home_route}}"
            link "Shop" to "{{shop_route}}"
        end
    end
end
```

Use it on any page:

```pri
page "Home" at "/"
    use "StoreHeader" brand "SOLE DISTRICT" home_route "/" shop_route "/shop"
    heading 1 "MAKE EVERY STEP COUNT."
end
```

Rules in this version:

- Define components inside the top-level `site` block.
- Give each component a unique name.
- Declare properties in parentheses, separated by commas.
- Supply every declared property exactly once when using the component.
- Use `{{property_name}}` to insert a property into text or link values.
- Properties are quoted strings, limited to 1,000 characters.
- Components are expanded into the page before the Web Document IR is validated and rendered.

Nested component calls, typed properties, default values and child-content slots are future language features.

## 9. Change products and prices

In the Shop page, edit the card blocks:

```pri
card "District Runner"
    text "Everyday runner • Lightweight feel • Multiple sizes"
    heading 3 "R 899"
    button "Enquire about this shoe" to "/contact"
end
```

Replace the demonstration product names, descriptions and prices with verified store information. The example prices are not real offers.


## 10. Search and social metadata

Each page can define a search description and an absolute canonical URL:

```pri
page "Shop" at "/shop"
    description "Explore the collection and enquire about sizes and availability."
    canonical "https://your-real-domain.example/shop"
    heading 1 "STEP INTO YOUR STYLE."
end
```

The description is emitted as a search-engine description and Open Graph/Twitter summary metadata. The canonical URL is emitted as a canonical link. Replace the example domain with the real public URL before publishing; do not publish a placeholder canonical URL. If no explicit description is supplied, the first page text block is used as a fallback.

## 11. Rebuild after each change

Run the check and build commands again:

```bash
pri check sole-district.pri
pri build-web sole-district.pri --out dist
```

Refresh the browser to inspect the updated output.

## 12. Publish when ready

The `dist` directory is static website output and can be deployed to Cloudflare Pages after you have reviewed all pages, links, assets, prices, contact details and mobile layouts.

## Current limitations

This is an initial website-language subset, not the full visual PRIMORA Studio. It currently supports pages, themes, colour overrides, headers/navigation, sections, containers, grids, cards, headings, text, links, buttons, image references and footers.

It does not yet provide checkout, payment processing, cart, inventory, customer accounts, server-backed forms, CMS, animations, reusable user-defined components or drag-and-drop editing. The contact page's email link is a simple mailto link, not a form submission backend.
