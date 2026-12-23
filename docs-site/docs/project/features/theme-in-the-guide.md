---
icon: lucide/sun-moon
---

# Screenshots and help that follow the theme

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v1.0.0](../roadmap.md#v100) | Done | [#157](https://github.com/mark-me/sleeve-shelf/issues/157) | [Light or dark](../../user/settings.md#light-or-dark), [The guides describe what the app does](guides-checked.md) |

## Why

The user guide showed the app in its light theme only, also to someone who reads it in the dark theme. And the help in the app chose its theme by itself: with the app switched to dark, it still followed the device.

## What you see

Read in the dark theme, the user guide shows the app in the dark; in the light theme, in the light. The help opened from the app has the theme of the app.

## Rules

- Every screenshot is there in both themes, taken from the same data. Switching the theme switches them at once, and enlarging one shows the same one.
- The help the app serves itself follows the theme chosen in the app, or the device when none was chosen. Switched in the app while the help stands open, it goes along. It has no theme button of its own.
- The documentation on GitHub Pages keeps its own button. It is at another address, and cannot see what was chosen in the app. An app without a built help opens GitHub Pages as its help, so the same goes there.

## Not included

- Screenshots in Dutch: the guide is in English only.

## Done when

- [x] The script takes every screenshot in both themes
- [x] The user guide shows the screenshot of the theme it is read in, enlarged too
- [x] The help in the app follows the app's theme
- [x] A test checks that every screenshot has its light and its dark version
