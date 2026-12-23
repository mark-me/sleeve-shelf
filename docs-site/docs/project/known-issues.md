---
icon: lucide/bug
---

# Known issues

Problems found and not fixed yet. **Decision** in the Issue column marks one that waits for the owner's choice. A choice made without asking stays here until the owner has looked at it. A fixed issue leaves this page.

## Packages

| Issue | Risk | Impact | More |
| ----- | ---- | ------ | ---- |
| Pillow, the package the app opens images with, can crash on a crafted image in its `ImageMath` part ([CVE-2026-137940](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9)). There is no Pillow release with a fix yet | Low | None known: the app does not use `ImageMath` | [#169](https://github.com/mark-me/sleeve-shelf/issues/169) |
