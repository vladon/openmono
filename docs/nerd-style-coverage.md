# Proposal: full Nerd style coverage

See anomalyco/openmono#14 and the Medium request in anomalyco/openmono#13.

## Font builds

- Build OpenMono Nerd and OpenMono Kinky Nerd for nine weights, five widths, and both slants (90 styles each).
- Keep the existing family and PostScript names for the four current OpenMono Nerd faces. Give OpenMono Kinky Nerd distinct names.
- Preserve the existing terminal spacing, status glyphs (U+26A0, U+2713, U+2717), and the OpenCode logo (U+10C0DE). Size added icons to the corresponding cell: 600, 562, 525, 488, or 450 units per 1,000 em.
- Ship paired TTF and WOFF2 files, with icon notices and license texts for each Nerd package.

## Release checks

- Compare style filename suffixes against the corresponding base family for each format. This catches a missing face even if the total file count is correct.
- Verify icon coverage and one-cell advances at each width. Compare the current four Nerd faces with the previous release for coverage and terminal spacing.
- Publish a standalone Kinky Nerd archive and include it in the all-families archive. Update the download page and terminal instructions with the new release.

## Prototype results

Local TTF prototypes built using v1.001 and Nerd Fonts Patcher v3.5.1 each yielded 90 faces. FontTools checks covered source outlines, advances, line metrics, and layout tables. FreeType checks covered text rendering and representative icons. The OpenMono prototype included 43 code points present only in the shipped Nerd build relative to the base-plus-patcher output. The proposed official build still needs compatibility checks against the four shipped Nerd faces.
