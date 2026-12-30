# UI review

Reviewed 30 December 2026 against the fresh desktop, phone, tablet, dark-mode, large-text and interaction captures in `qa/refresh-2026-12-30-review/`.

| Area | Score | Finding |
|---|---:|---|
| Visual hierarchy | 4/5 | The inconclusive main result, control and saved task appear before the longer paper and extension sections. The paired-difference chart and case bench remain prominent. |
| Typography and readability | 4/5 | Fira Sans and Fira Mono separate prose from identifiers and figures. The 390px phone and 768px tablet stayed within the viewport at 250% and 200% text. The content is necessarily long for a 100-task case tool. |
| Layout and responsiveness | 4/5 | Desktop, tablet and phone reading order held. The task evidence and policy comparison stack cleanly on a phone. |
| Interaction | 5/5 | Task selection, next/previous, policy comparison, question playback, random-run disclosure and checked export passed. |
| Accessibility | 4/5 | Nine axe states reported zero violations. The first keyboard focus is the skip link and reduced-motion mode stays static. A VoiceOver session was not run. |
| Performance | 5/5 | Lighthouse lab scores were 100 for performance, accessibility and best practices on mobile and desktop. CLS and TBT were zero. LCP was 0.8s mobile and 0.2s desktop. SEO scored 54 because the site retains `noindex`. |

Overall 26/30. This is an interface and automated accessibility review, not a usability study with researchers. The site reports an inconclusive primary result, and no study values were changed.
