# HOLLOW KIN — Flashbacks (memory cutscenes)

Added 2026-11-29 from the owner's references (a carousel in red fog, a night train, shadowy children, the dark
figure in the corner). Each flashback is a short memory vignette played as a cutscene: the camera cuts away to a
small "memory set" built off-map in that level, graded and fogged in its own colour, then cuts back. They are
triggered as Max goes deeper and tell the Hunt siblings' story from **Max's** side first and **Emilia's** side later,
so the closer he gets to her, the more we are inside her head.

Style: silhouettes and half-lit faces, heavy fog, practical light sources only (carousel bulbs, train windows, a desk
lamp), slow push-in camera, a low tone instead of music, a hard cut back to the present. Voices are Kokoro lines in
`tools/voice/lines.py` (ids `flash_*`); young Emilia uses `af_sky` at a faster speed, young Max `am_echo` slightly
faster.

| # | Where it triggers | Memory | Whose | Set / mood |
|---|-------------------|--------|-------|------------|
| 1 | B1, first sight of the Hollow Child | **The Carousel.** Millbrook county fair. Em is six, on a painted horse; Max, twelve, keeps losing sight of her as it turns, and panics every time until she comes round again. | Max | Carousel in red fog, string lights, empty fairground. The carousel slows; the horses' eyes catch the light wrong. |
| 2 | B3, the paediatric ward | **The Night Train.** After their mother's funeral. Em (nine) asleep on Max's shoulder; a social worker across the aisle with a folder. Max promises nobody is splitting them up. | Max | One train carriage at night, rain on the windows, flickering cabin strip lights, passing signal lights. |
| 3 | B8, after Hale | **The Letter.** Six days ago. Max at a kitchen table, the state letter, the phone he doesn't call. He signed the custody papers at eighteen because he couldn't feed them both. | Max | Small kitchen, one hanging bulb, rain, the letter in the light. |
| 4 | B10, the drawing on the wall | **The Man With the Torch.** Emilia in her cell, drawing. The figure in her picture is her brother. A nurse's shadow at the door. | Emilia | A white cell, a dark figure in the corner, crayons, a single slit of corridor light. |
| 5 | B13, the children's dorm | **Lights Out.** The children whispering in the dark about who will come for them. Sofi says her dad is coming. Em says hers is "my brother, he always finds me." | Emilia | Five beds, five pairs of faintly glowing eyes, a nurse's torch sweeping the room. |
| 6 | B15, before L-03 | **Always.** Back on the carousel, but it's Emilia's memory now and she's the one watching Max go round. | Emilia | The carousel again, now in cold blue, no music. Hard cut into the reunion. |

## Lines

**1 · The Carousel**
- EM (6): "Max! Max, look! I'm going faster than you!"
- MAX (12, under his breath, scared): "Where'd she go... where'd she — okay. Okay. There you are."
- EM (6): "You looked so scared. ...Will you always find me?"
- MAX (12): "Always. That's the rule. I always find you."

**2 · The Night Train**
- MAX (17): "She's asleep. Don't wake her up to tell her where she's going."
- SOCIAL WORKER: "Mr. Hunt, you're seventeen. In four months the state—"
- MAX (17): "In four months I'm eighteen. Nobody's splitting us up. Nobody."

**3 · The Letter**
- MAX (reading): "'...regret to inform you that the placement did not proceed...' Did not proceed. What does that even mean?"
- MAX: "I should've called. I should've called every week."

**4 · The Man With the Torch** (Emilia's view)
- EM (15, whispering to the drawing): "That's you. You've got a torch because it's dark down here. You're coming down the stairs."
- NURSE (off): "Lights out, L-03."
- EM: "He's coming. I drew him so he'd know the way."

**5 · Lights Out**
- SOFI (whisper): "My dad's coming. He drives the ambulance. He's just late."
- THEO: "Nobody's coming. Nobody ever comes."
- EM: "Mine is. My brother. He always finds me. That's the rule."

**6 · Always**
- EM (15, quiet): "You looked so scared every time I went round. I used to go round again just so you'd look at me like that."
- EM: "Always, Max. You said always."

## Built (2026-11-30)
`tools/unreal_mcp/place_flashbacks.py` builds each set off-map in its level (black enclosure, dressing, practical
lights, local fog, a bounded grade volume) and places a `BP_Flashback` trigger on Max's path: carousel at the Hollow
Child (Containment Wing), train mid-corridor B3, letter B8, cell B10, dorm B13, "Always" B15. During a memory the HUD,
touch buttons, ammo ring and tutorial cards are hidden (`BP_Flashback.FBHud`, `BP_Max.bCinematic`). All six were
played in PIE: voices, subtitles and the return to Max work. Characters are the pack figures (BP_Child / BP_Emilia),
standing; MetaHumans and posed (sitting/sleeping) characters are still to come.
