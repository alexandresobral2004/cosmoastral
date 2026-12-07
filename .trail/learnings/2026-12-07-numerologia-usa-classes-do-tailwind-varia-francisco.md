---
title: Numerologia usa classes do Tailwind; variáveis de cor de theme.css não existem na página
author: Francisco
date: 2026-12-07
branch: tailwind-fase-1
cost: { minutes: 1, tokens: 1428 }
id: l-9c72a7b1
scope: repo
status: active
src: agent
touches:
  - src/components/numerology/grade.tsx
  - src/components/numerology/life-timeline.tsx
---

## Decided
Migrate the numerology report from its own CSS (nr-*) to Tailwind classes, as part of the site's Tailwind migration in slices. Fixed colors become literal values (text-white, #fff) because the page does not load theme.css. Repeated class strings live in one constants module, because copying them across files let the rules drift apart.

## Tried and ruled out
Replacing #fff with var(--color-ffffff) and other colors with var(--color-*) fails: those variables are defined only in theme.css, which this page does not import, so the white hero text and grays disappear.

## Watch out
Tests that asserted style classes (nr-now, nr-tl-seg-current, nr-chips) now assert data attributes (data-now, data-current, data-chips), because a style class can change or vanish and would break the test for no reason.

In the code: src/components/numerology/report-classes.ts; src/components/numerology/grade.tsx (data-now marker); src/components/numerology/life-timeline.tsx (data-current).
