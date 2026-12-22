---
icon: lucide/map-pin
---

# Location rules

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.1.0](../changelog.md#v010) | Released | — | [User guide](../../user/sorting.md) |

## Why

Some records stand in a certain cabinet on purpose. A location rule keeps them there whatever a proposal would do.

## What you see

The [user guide](../../user/sorting.md) describes it as its user meets it.

## Rules

- **Add a rule**: choose what it is for (a cluster, a family, an artist, or one album), pick the name from the list, choose the cabinet, and optionally note why. A target has one rule: a new rule for the same target replaces the old
- **Rules**: each rule with its target, cabinet, and note, and a remove action. A rule whose target or cabinet no longer exists is shown as such
- **Suggested from your layout**: above the form, per cabinet, the rules the current layout hints at: each names its target, the number of albums it is read from, and the cabinet a proposal would otherwise put them in. "Add these rules" makes all suggestions for that cabinet at once — they are read from one cabinet, so they belong together — with the note "Suggested from the layout"; single rules can be removed afterwards. "Not needed" turns them down for good: they are not made again, and neither is anything more specific they cover. The screen points out that a cabinet that should be left out of sorting altogether is better marked so under Cabinets & shelves, after which it needs no rule. The number of suggestions is shown on the Dashboard and behind Location rules in the menu
- **A rule binds, it does not reserve** ([D8](../decisions.md#d8)): what it names stands in its cabinet and nowhere else, and the room left there is filled with the rest of the row. A cabinet that should hold only what the owner put there is kept outside the sorting instead
- Rules are sorting inputs: they take effect the next time a proposal is generated (see [the sorting](sorting.md#placement))

### Suggested from the layout

- The layout as it stands is compared with the proposal a sort without any rule would give. A cluster, family or artist whose albums all stand in one cabinet, while that proposal would put most of them in a cabinet more than one step away in walking order, is taken to be kept there on purpose — and so is an album standing apart from the rest of its artist (an artist with at least 4 albums, at least 75% of them in one cabinet). The most general explanation is suggested: what a cluster suggestion covers is not suggested again per family, artist or album. Suggestions are shown on the Location rules screen, per cabinet, and are added or turned down per cabinet; nothing is added by itself (see Location rules)

### Settled along the way

- The thresholds of rule suggestions: 2 albums for a cluster, family or artist; 4 albums and 75% for an album apart
- **Rule suggestions** do not weigh why something stands where it does, so a cabinet that simply overflowed into its neighbour two steps on would be suggested as a rule
