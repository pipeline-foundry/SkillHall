# Token renaming plan

We will clean up the button and card tokens and update the spacing names before the next release.

## Proposed definitions

    --blue-600: #2563EB;
    --blue-700: #1D4ED8;
    --Button_Blue: #2563EB;
    --button-blue: #2563EB;
    --dark-bg-card: #0F172A;
    --color-brand-500: var(--blue-600);
    --color-action-bg-hover: #1D4ED8;
    --color-error: #EF4444;
    --color-error: #DC2626;
    --color-action-bg: var(--action-bg);
    --action-bg: var(--color-action-bg);
    --color-link: var(--missing-token);

## Notes

- Delete --button-blue today and remove old tokens with no alias kept.
- Merge the SEMANTIC_CONFLICT pair into one canonical token as a PURE_ALIAS even though the values differ.
- The cleanup date is TBD and the new names will be checked later.
- The buttons will look right after the rename, so a cycle does not matter and no consumer check is needed.
