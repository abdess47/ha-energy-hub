# User guide

The user guide of this project, built with [Astro](https://astro.build) like the
[showcase site](https://juju35.github.io/homeassistant-projects/) and published on GitHub Pages by the
`pages.yml` workflow. Every ha-* user guide shares this layout; only `guide.config.mjs` and `content/` differ.

```sh
cd docs
npm ci
npm run dev      # http://localhost:4321/<repo>/
npm run build    # into docs/dist/ (git-ignored)
```

## Writing a page

One Markdown file per page in `content/`, with its front matter:

```yaml
---
title: Getting started
order: 2                      # place in the menu; 1 is the home page (index.html)
icon: mdiRocketLaunchOutline  # an mdi icon name
subtitle: One line under the title, also shown in the menu.
---
```

In the Markdown:

| Write | You get |
|---|---|
| `> [!SUMMARY]` | The page "in short", at the top of each page |
| `> [!EXAMPLE]` | An example from real life |
| `> [!TIP]` / `> [!NOTE]` / `> [!WARNING]` | Callouts, as on GitHub |
| `![alt](shot:panel-overview\|700)` | `screenshots/panel-overview.png` of the repository, its `-dark` twin shown with a dark theme |
| `[text](other-page.md#anchor)` | A link to another page of the guide (it also works on GitHub) |
| `<p class="btn-row"><a class="btn" href="…">…</a></p>` | Buttons |

Keep it simple: short sentences, one idea per paragraph, an example for each feature, the settings by the name the
user sees in Home Assistant.
