# Continuous text display during AI read-aloud for ages 2–5 (EFL, 320x240 screen)

Scope note: about 15 tool calls. Several primary pages (PMC full text of Takacs et al. 2015, NAEYC, Epic support, BDA style guide) were blocked (403/404/captcha), so some findings rely on abstracts or secondary summaries. These are flagged.

## 1. What research says about synchronized word highlighting for pre-readers / emergent readers

### Takeaway
Synchronized ("karaoke" / bi-modal) highlighting reliably pulls young children's eyes toward print, roughly doubling looking time on text in one kindergarten eye-tracking study. It improves print awareness (concepts of print). Evidence that it improves word recognition or vocabulary in 2–5-year-olds is weak or mixed. Pre-readers still look mostly at pictures. The one tested timing value is a highlight that leads the audio by about 300 ms, tested on 10–12-year-olds and adults, not preschoolers.

### Cited Findings
- Liao, Chang, Huang & Sung (2020), *Computers & Education* 144, 103703. Sample: 61 Taiwanese children aged 4–5, 4-week intervention. When print and picture areas were the same size, children looked at print for over 19% of reading time. Highlight-synchronization raised attention to print from about 19% to about 38%. Both the highlight-sync design and an explicit "print discussion" design improved print awareness. — [NTNU abstract](https://scholar.lib.ntnu.edu.tw/en/publications/electronic-storybook-design-kindergartners-visual-attention-and-p-2/)
- Arslan-Ari & Ari (2021), *J. Research on Technology in Education*, pre-K, narrated e-book with visual cues. About 82% of gaze went to pictures and about 16% to text. Children understood the story, but only 2 children improved on word recognition. The sample was very small (reportedly 8 children, single session; weaker evidence). — [T&F abstract](https://informahealthcare.com/doi/abs/10.1080/15391523.2021.1938763); [X-MOL](https://www.x-mol.com/paper/1410676665439014912)
- Classic eye-tracking work (Evans & Saint-Aubin 2005; Justice et al.) found preschoolers fixate print less than about 5–7% of the time during typical shared reading. Attention to print rises significantly when adults point to, track or talk about print ("print referencing"). — [Frontiers in Psychology 2017 review](https://www.frontiersin.org/articles/10.3389/fpsyg.2017.00791/pdf); [LibreTexts: Print Referencing](https://socialsci.libretexts.org/Courses/Northeast_Wisconsin_Technical_College/Early_Language_and_Literacy_(NWTC)/06%3A_Concepts_of_Print/6.04%3A_Print_Referencing)
- Pre-readers attended more to words in print-salient displays than in picture-salient ones. Beginning readers showed no such difference. — [Reading and Writing 2015](https://link.springer.com/article/10.1007/s11145-014-9531-2)
- A print-referencing e-book on a smart board for kindergartners produced large gains in print knowledge (ηp² = .474) and phonological awareness (ηp² = .370) versus controls. Vocabulary learning was not hindered. — [Leiden University (van Dijken)](https://www.universiteitleiden.nl/en/research/research-output/social-and-behavioural-sciences/print-referencing-during-e-storybook-reading-on-a-smart-board-for-kindergartners-to-promote-early-literacy-skills)
- Gerbier, Bailly & Bosse (SLaTE 2015). Pilot tests with adults found that strict audio–visual synchrony was uncomfortable: "the word under focus should precede speech production by 300ms on average." A strong highlight (yellow background plus a text color change) "bothers adult readers." The final design kept the background unchanged and switched only the current word's color from light gray to black. In 10–12-year-olds, synchronized reading gave fewer but longer fixations and improved semantic recall. The authors list the best lead time and the best unit size (word vs. syllable) as open questions. — [Gerbier et al. 2015 (ISCA)](https://www.isca-archive.org/slate_2015/gerbier15_slate.pdf)
- Gerbier, Bailly & Bosse (2018), *Computer Speech & Language* 47:74–92. In children, orthographic and semantic learning did not benefit from synchronization compared with unassisted reading-while-listening. — [British Library record](https://eld.bl.uk/catalog/100151514593_0x000001); [HAL](https://hal.archives-ouvertes.fr/hal-01575227)
- Takacs, Swart & Bus (2015), *Review of Educational Research* 85(4):698–739, meta-analysis. Technology-enhanced stories gave a small, significant extra benefit for comprehension. A companion paper reports that interactive features, whether or not they related to the story, reduced the benefits of e-stories. (Only the abstract was seen; the full text was blocked.) — [PMC4647204](https://pmc.ncbi.nlm.nih.gov/articles/PMC4647204); [Frontiers 2014](https://doi.org/10.3389/fpsyg.2014.01366)
- An e-book with a built-in dictionary plus highlighted text produced gains in word meaning and word reading. Kindergartners gained more in word reading than first graders. — [Korat et al. (K-1 study PDF)](https://people.cs.vt.edu/~shaffer/cs6604/Papers/K1grade.pdf)
- Roskos and colleagues stress text highlighting ("bi-modal text": words highlighted in sync with narration) as a key design feature of educational e-books. In one cited study, children spent 43% of e-book time on games rather than text. — [Reading Rockets / Roskos](https://www.readingrockets.org/article/teaching-interactive-picture-e-books-grades-k-6); [NAEYC 2016 (via search snippet; page 403)](https://www.naeyc.org/resources/pubs/yc/may2016/ebooks-for-children); [Roskos, Brueck & Widman 2009](https://www.ncolr.org/issues/jiol/v8/n3/investigating-analytic-tools-for-e-book-design-in-early-literacy-learning.html)
- A Leiden thesis review reports that static illustrations were more strongly linked to word learning than animated ones, and that moving parts of illustrations attract attention. (Student thesis; weaker evidence.) — [Leiden thesis](https://studenttheses.universiteitleiden.nl/access/item%3A2659957/view)

### Inferences
- For ages 2–5, the realistic goal of highlighting is print awareness and joint attention to print (left-to-right, word boundaries, the spoken word matching a written word). It is not decoding. Words that get recognized will mostly be a few repeated target words.
- Highlighting works best when print is large and salient relative to the picture (Liao: equal area). On a 320x240 screen, give text at least about 40–50% of the area when the goal is print attention.
- A subtle highlight (dim-to-dark color change, or an underline) is preferable to flashy background blocks. Use about 150–300 ms visual lead as a starting value, then tune it on device (TODO: no preschool data).
- Avoid animations or decorations near the text that compete with it.

### Gaps
- No preschool-specific study of the optimal highlight lead time or unit size (word vs. syllable vs. phrase) was found.
- No study found directly tested synchronized highlighting with EFL learners aged 2–5.
- Full effect sizes and moderators from Takacs et al. (2015) were not verified (full text blocked).

## 2. Best practices from children's reading apps

### Takeaway
Commercial read-along apps converge on one pattern: narrator-synced word-by-word highlighting on a stable page of text with a picture, tap-a-word to hear it, and page turns only at story-page boundaries. Public documentation is thin, and these are design conventions, not evidence.

### Cited Findings
- Epic Read-to-Me: follow-along word highlighting is on by default. It can be switched off on iOS and web, but not on Android. Epic says it helps early readers connect spoken pronunciation with the printed word. (From a search snippet; the page returned 403.) — [Epic support](https://support.getepic.com/hc/en-us/articles/360027662011-Do-Read-to-Me-books-offer-word-highlighting)
- Vooks (animated storybooks): highlighting is always on, with the same read-along structure in every story, and is marketed as suitable for pre-readers. — [Vooks word highlighting](https://info.vooks.com/vooks-word-highlighting)
- Google Play Books Reading Practice highlights text as the child reads aloud, offers tap-to-hear and "sound it out" syllable playback, and lists missed words at the end of each page. — [Google blog](https://blog.google/products/google-play/build-reading-skills-with-a-new-google-play-books-feature/)
- Tap-to-hear and syllable breakdown are common add-ons (Readability, TapNRead). — [Readability (App Store)](https://apps.apple.com/us/app/id1477213383?l=en-us); [TapNRead (App Store)](https://apps.apple.com/app/tapnread/id6761431811)

### Inferences
- The common pattern is a page that stays still while the highlight moves. Content changes only at a page or sentence boundary. This matches the "screen should not jump" requirement.

### Gaps
- No usable public design documentation was found for Khan Academy Kids, Starfall, Reading Eggs, Duolingo ABC or Amazon Kids read-along (not searched in depth because of the tool budget).

## 3. Screen stability: flicker, switching, card duration, "last N words"

### Takeaway
No research was found that sets durations for word cards or "last N words" strips for preschoolers. Guidance must come from general principles: keep a stable page per sentence, move only the highlight, never flash, and avoid moving decoration. Tune durations on device.

### Cited Findings
- WCAG 2.3.1: content must not flash more than 3 times in any one-second period. — [W3C Understanding 2.3.1](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html)
- Moving parts of illustrations draw children's attention (eye-tracking review), and interactive or extra features reduce e-story benefits. Both support keeping the screen calm. — [Leiden thesis](https://studenttheses.universiteitleiden.nl/access/item%3A2659957/view); [Takacs et al. 2014](https://doi.org/10.3389/fpsyg.2014.01366)
- A strong highlight bothered even adult readers. A color shift of the current word only (gray to black) was preferred. — [Gerbier et al. 2015](https://www.isca-archive.org/slate_2015/gerbier15_slate.pdf)

### Inferences (design proposals, not evidence)
- **Unit of change = one sentence (or one short line), not one word.** Lay out the whole sentence at once, move only the highlight across it, and keep the sentence on screen about 1–2 s after the audio ends before switching.
- **Already-read words stay visible.** In the current sentence, keep spoken words dark and upcoming words gray (the Gerbier style). This acts as the "last N words" strip without extra UI.
- **Target word card:** when the AI says a target vocabulary word, show a picture plus the word as a card. Keep it until the next target word or about 3–5 s minimum. Do not swap it on every Vietnamese filler word. (TODO: tune; no source.)
- **Transitions:** a short cross-fade or slide of about 150–250 ms. No flashing, no repeated blinking of the highlight. (General UI practice; no child-specific source found.)
- **Debounce:** ignore transcript updates shorter than about 300–500 ms so ASR or TTS timing jitter does not cause re-layout. (Engineering inference.)

### Gaps
- No empirical data was found on optimal word-card display time or transition style for ages 2–5.

## 4. Typeface, size, spacing, contrast, and mapping to a 2.8" screen

### Takeaway
Use a sans-serif literacy font with single-storey "a" and "g" (Andika is free under OFL). Use lowercase for words, with a large x-height (about 5 mm or more is the largest size tested, in 7–9-year-olds; younger children read faster with larger text). Use extra letter spacing and dark-on-light, high-contrast text. On a 57.6 x 43.2 mm, 320x240 panel, this means about 1–2 short lines and about 3–6 words per screen.

### Cited Findings
- Andika (SIL): a sans-serif made for literacy and beginning readers, with single-storey "a" and "g" and capital I, lowercase l and digit 1 clearly distinct. It is free under the SIL OFL. Andika New Basic covers only Basic Latin and Latin-1. Full Andika covers Vietnamese diacritics, which matters for mixed text. — [SIL design doc (CTAN)](https://ctan.csail.mit.edu/fonts/andika/doc/design.pdf); [Wikipedia: Andika](https://Www.wikipedia.org/wiki/Andika_(typeface))
- Hughes & Wilkins (2000): 5–7-year-olds' reading speed fell as text size decreased. They read fastest on text designed for 5–6-year-olds. — [Essex repository](https://repository.essex.ac.uk/1476/)
- Wilkins et al. (2009), ages 7–9: sentences were verified 9% faster in a larger font (Arial, x-height 5.0 mm vs. 4.2 mm), and measured reading age was 4 months higher. — (search summary of Wilkins et al. 2009; [eScholarship related PDF](https://escholarship.org/content/qt5m91913s/qt5m91913s.pdf?t=rxyaxl))
- Suggested sizes: 14–18 pt for Grade 1 and 12 pt for Grade 5. Literature results are inconsistent by age. — [McNeese paper](https://www.mcneese.edu/wp-content/uploads/2020/08/ajpr9.pdf)
- A commercial (non-peer-reviewed) guide suggests 24 pt or more for ages 3–5. — [WhatFontIs blog](https://www.whatfontis.com/blog/childrens-book-typography-guide/)
- BDA Dyslexia Style Guide (secondary summaries): dark text on a light, not pure white, background with sufficient contrast; plain backgrounds without patterns. The 2018 guide recommends letter spacing of about 35% of average letter width. Dyslexia Scotland gives a different baseline (30–35% of font size). — [Smashing Magazine](https://smashingmagazine.com/2021/11/dyslexia-friendly-mode-website); [Dyslexia Scotland](https://dyslexiascotland.org.uk/dyslexia-friendly-typed-formats)
- WCAG contrast: at least 4.5:1 for normal text (1.4.3) and 7:1 for enhanced contrast (1.4.6). — [W3C Understanding 1.4.6](https://www.w3.org/WAI/WCAG22/Understanding/contrast-enhanced.html)

### Inferences (mapping to the device)
- Panel: 2.8" at 4:3 gives about 57.6 x 43.2 mm active area, so about 0.18 mm/px (about 141 ppi). The task brief says about 57 x 43 mm. Confirm with the module datasheet (TODO).
- An x-height of about 5 mm is about 28 px. Andika's x-height-to-em ratio was not verified (TODO). Assuming about 0.5 em, the font would be about 50–56 px. A child at about 30–40 cm viewing distance may need this or larger. That gives at most about 2 lines of text at about 56 px with line spacing, leaving roughly 100–120 px of height for a picture.
- At about 56 px, Andika glyphs average roughly 25–30 px wide plus extra tracking (estimate), so a line of 300 px holds about 10–11 characters. In practice that is **2–3 short words per line and 3–6 words per screen**. Longer sentences must be split into phrase chunks at natural pauses.
- For a single target word card, use larger text (about 64–80 px), lowercase, centered, with the picture above.
- Colors: near-black text (#1a1a1a) on cream (#FFF8E7). Spoken or highlighted words get one saturated accent color or an underline; upcoming words are mid-gray but still at least 4.5:1 contrast if they must stay readable (trade-off: Gerbier's light gray is lower contrast by design).
- Use lowercase except for "I" and names. Single-storey a and g match the handwriting shapes children are taught.

### Gaps
- Andika's metrics (x-height ratio, average advance width) were not measured; render a test on the actual ST7789 panel.
- No research covers typography on tiny screens for 2–5-year-olds. All sizes are extrapolated from print studies with 5–9-year-olds.

## 5. Mixed Vietnamese/English teacher speech: target words only or full captions?

### Takeaway
No study addresses 2–5-year-old EFL learners with code-switching AI speech. Given pre-readers' low print attention and the small screen, the defensible choice is to show **only the English target text** (the English sentence being modeled, or the target word card) and to show nothing new for Vietnamese talk. This is an inference.

### Cited Findings
- For children (grades 5–6), English captions led to better word-form recognition than L1 subtitles in one study. An earlier year-long study with children found no difference. — [Casulleras 2023 thesis (UB)](https://diposit.ub.edu/bitstreams/195b979f-30b3-416f-8752-bcd2e4e87fc6/download)
- L1 subtitles also helped young learners pick up words (Koolstra & Beentjes 1999, secondary citation). — [Peters (KU Leuven)](https://lirias.kuleuven.be/bitstream/123456789/652883/2/Peters_imagery_final.pdf)
- Same-language (intralingual) subtitles look stronger for older learners. Effects depend on age, proficiency and language distance. — [Peters 2019, JoSTrans](https://www.jostrans.org/article/download/5992/6124?inline=1); [ELT Journal review](https://dbpia.nl.go.kr/eltj/article/74/2/105/5781829)
- Research on young classroom beginners is thin. — [Casulleras 2023](https://diposit.ub.edu/bitstreams/195b979f-30b3-416f-8752-bcd2e4e87fc6/download)

### Inferences
- Children aged 2–5 cannot read either language. Captions here are print exposure, not comprehension aid. Showing Vietnamese text would dilute attention to English print and cause screen churn. Recommended rules:
  - Show only English. While the AI speaks Vietnamese, keep the last English sentence or card on screen, or show a calm "listening/owl" state.
  - Show the full English sentence only when it is short (6 words or fewer) and is a model sentence the child is meant to repeat. Otherwise show only the target word plus a picture.
  - Requires the server to tag English spans or target words (for example from the lesson plan) rather than relying on raw ASR captions.

### Gaps
- No direct evidence on code-switched captions for preschool EFL learners. A classroom A/B trial on the device would be needed.
