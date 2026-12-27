# Making the map feel alive, and colour that guides the eye

Research guide for Caught In 4K. It covers how to make the map feel alive, how colour can
direct attention, and how to keep both phone-safe. This is research only: no code or assets
were changed. The map, VFX, SFX, and UI threads apply it.

## Summary

1. **Alive without cost:** most of the feeling comes from a few cheap, looping or event-driven
   details (sound beds, sparse ambient particles, a handful of animated props, reactions to the
   player), not from more parts.
2. **Colour as a map of attention:** use saturation and value to make the things the player
   should look at (Wi-Fi spots, moments, interactables, the subject being filmed) stand out
   from a calmer, more desaturated world.
3. **Phone first:** everything below has a budget. Test on a low-end device before accepting
   a change.

## What the research says

### Performance baseline (Roblox)

- Roblox's design guidance uses "1,000 draw calls and 1,000,000 triangles" as an example
  budget for a baseline device. It is an example from Roblox's own testing, not a hard
  target. [Design for performance](https://create.roblox.com/docs/performance-optimization/design)
- At 60 FPS the frame budget is 16.67 ms. Any per-frame task over about 16 ms drops the
  game below 60 FPS. The same page says a 100 ms task run every frame caps the game at 10 FPS.
  [Design for performance](https://create.roblox.com/docs/performance-optimization/design)
- Lower-end mobile devices have tight memory limits and can crash from out-of-memory errors.
  Test on a baseline low-end device throughout, and test visuals at the lowest and highest
  quality levels. Do not tie visual effects to `SavedQualityLevel`.
  [Design for performance](https://create.roblox.com/docs/performance-optimization/design)
- Use built-in materials where possible, reuse meshes and textures, avoid layered
  transparency, and prefer event-driven code over per-frame work.
  [Design for performance](https://create.roblox.com/docs/performance-optimization/design)
- Particle rate: a DevForum discussion reports that high emission rates had little effect on
  a desktop machine but affect low-end devices more. It also recalls a particle cap of about
  16k on screen, which is unverified. Keep total particle count far below that and test on
  phones. [DevForum: ParticleEmitter Rate](https://devforum.roblox.com/t/does-the-particleemitter-rate-have-a-significant-affect-on-performance/3006334)
- Streaming: instance streaming is recommended for large places. It reduces memory and
  improves frame rate. [Design for performance](https://create.roblox.com/docs/performance-optimization/design)

### Ambient sound (Roblox)

- Layer audio in three roles: a continuous **tonal bed** (low hum or wind), an **ambient
  bed** that defines the place (for example, wind in trees), and **foreground one-offs**
  (birds, car horns, footsteps) that play over the beds. Add **walla** (looped crowd
  murmur) for towns.
  [AmbientSorcery, Environmental Audio tutorial](https://devforum.roblox.com/t/ambientsorcery%E2%80%99s-tutorial-1-creating-compelling-environmental-audio/3507022)
- Trigger foreground sounds at random intervals, with several variations each, so the same
  sequence is rarely heard twice. Avoid pre-mixed loops that bake everything into one track.
  [AmbientSorcery, Environmental Audio tutorial](https://devforum.roblox.com/t/ambientsorcery%E2%80%99s-tutorial-1-creating-compelling-environmental-audio/3507022)
- Beds should be 30 seconds or longer. One-offs should be short.
  [AmbientSorcery, Environmental Audio tutorial](https://devforum.roblox.com/t/ambientsorcery%E2%80%99s-tutorial-1-creating-compelling-environmental-audio/3507022)
- The same source does not cover spatial sound, rolloff, or reverb, so those are left to
  our own tests.

### Colour and attention (Pixar and film)

- A colour script is a sequence of colour keys that maps mood and emotion over a film's
  arc, drawn before most of the film exists. Its job is to check that temperature and
  intensity land where the story needs them.
  [ColorSift: Pixar colour scripts](https://colorsift.com/articles/pixar-color-scripts-mapping-movie-emotion)
- *Up*: the palette warms and saturates during the marriage, drains to muted beige and grey
  after Ellie dies, and gradually regains saturation as Carl starts his journey.
  [ColorSift: Pixar colour scripts](https://colorsift.com/articles/pixar-color-scripts-mapping-movie-emotion)
- *WALL-E*: a limited tan-and-orange palette makes the first green (a plant) feel striking.
  The Pixar colour-script technique is used to plan hues across the film.
  [Film colour article](https://www.ted.com/ideas/how-color-helps-a-movie-tell-its-story/)
- *Inside Out*: each emotion has a fixed colour (Joy yellow, Sadness blue, Disgust green,
  Fear lavender, Anger red). A fixed colour code helps the audience read a system.
  [ColorSift: Pixar colour scripts](https://colorsift.com/articles/pixar-color-scripts-mapping-movie-emotion)
- *The Incredibles*: dull grey tones in one scene convey depression. Colour changes shape the
  feeling of a place. [Film colour article](https://www.ted.com/ideas/how-color-helps-a-movie-tell-its-story/)
- Visual hierarchy, from a short animated game (*Coffee Run*): the interactable elements
  are pure white so they can be found and tracked, while background characters are flat,
  low-detail silhouettes. Set the subject apart from the background colour on purpose.
  [Blender Studio: colour scripting](https://studio.blender.org/blog/color-scripting/)
- Transitions: avoid sudden colour shifts unless they are for drama or comedy. Gradual
  shifts fly under the radar. A colour that carries over between scenes keeps flow.
  [Blender Studio: colour scripting](https://studio.blender.org/blog/color-scripting/)
- Good colour work should be felt subconsciously rather than noticed.
  [Film colour article](https://www.ted.com/ideas/how-color-helps-a-movie-tell-its-story/)

**Gap:** the sources do not give a systematic saturation or value rule. The rules below
combine the examples above with normal visual design practice. Test them on a phone screen.

## Map: list

Keep each item cheap. Each one is a looping or event-driven part, not a per-frame script.

1. **Ambient sound beds per district.** One tonal bed and one ambient bed per district
   (harbour water, city hum, jungle wind, house-front quiet). Use `SoundService` ambience,
   not a part per sound. Keep each bed 30 s or longer.
2. **Random foreground one-offs.** Birds in Monster Wilds, car horns in Cape City, gulls at the
   harbour. Trigger at random intervals, 4 to 6 variations each, with a cap of one or two
   playing at once per district.
3. **Walla** in Downtown and Cape City only, quieter than the beds.
4. **Sparse ambient particles.** Pollen in the jungle, dust in Haunted Side, fireflies at
   dusk. Low rate, short lifetime, a few hundred on screen at most, emitters parented to
   a district not to every prop.
5. **A few animated props.** Flags, fountain water (texture scroll, not moving parts),
   windmill or pier sign. Use `TweenService` or `CFrame` on a small number of anchored parts.
   Limit to about 10 per district.
6. **Reaction to the player.** Pigeons or birds that take off when the player gets close
   (distance check on a timer, not every frame). Lights that turn on at night when a player
   is near. Puddle splashes when a car passes.
7. **Day and night.** Change ambient and fog once every few minutes via `Lighting`, not per
   frame. Keep it slow so it is not noticed.
8. **Hero moment props.** One animated landmark per district (Neon Future sign, Haunted
   Side gate). These carry the district's identity.

## Colour guide

### Rules

- **Subject pops, world calms.** Keep the world (sky, streets, background buildings)
  mostly desaturated and mid-value. Reserve the most saturated colour for the things the
  player must see: Wi-Fi spots, moments, the subject, the trade dock.
- **One accent per screen.** Each view has one high-saturation accent colour. More than
  two competing accents cause fatigue and dilute the eye.
- **Value before hue.** Make the subject lighter or darker than its surroundings first.
  Colour alone is weak on a small phone screen.
- **Warm lights, cool shadows.** Warm light sources (lamps, sunset) with cool shade keeps
  depth without extra parts. Apply through `Lighting` and part colours.
- **Interactables are pure bright.** Wi-Fi spots and moment markers use one shared bright
  colour (for example, a warm white or gold) that appears nowhere else in the world.
- **Colour bridges between districts.** Use a shared accent (a yellow street light) so
  the eye carries across roads. Change palettes gradually, over the road between districts.
- **Mood by district (from the WORLD table):**
  - Downtown: neutral grey-blue, gold accent.
  - Harbour: blue-green, cool, one warm accent (lantern).
  - Cape City: silver and white, one bold accent colour.
  - Toon Town: candy primaries, saturated. Keep only one bright per house.
  - Monster Wilds: green, muted, one red or orange accent.
  - Haunted Side: purple-grey, low saturation, a single cool accent.
  - Neon Future: dark base, saturated neon accents only on signs.
- **Transitions:** change palette over a road, not at a boundary. Do not snap.

### Checks before accepting a colour change

- Look at a screenshot at phone size (about 390 px wide). Can you find the subject in
  under a second?
- Squint or use greyscale: is the subject still the lightest or darkest thing?
- Is anything else in the view as saturated as the subject? If so, desaturate it.

## Code and UI: list

- Use `SoundService` ambient sounds and a small sound manager. Load and play sounds on
  demand, not all at once. Do not create one sound per prop.
- Use one event-driven timer per district for random triggers. No per-frame loops.
- Player-reaction checks run on a timer (for example, every 0.5 to 1 s), not on
  `RunService.Heartbeat`.
- Disconnect event connections that are no longer needed
  ([Design for performance](https://create.roblox.com/docs/performance-optimization/design)).
- Keep particle emitters parented to a district folder so they can be turned off when the
  player is far away (streaming will also help).
- Check the UI: highlight the interactable with the shared bright colour, not a new colour.
  Keep UI accent colour the same as the world's Wi-Fi spot colour so the player learns it.
- Do not tie effects to `SavedQualityLevel`
  ([Design for performance](https://create.roblox.com/docs/performance-optimization/design)).
- Read `StreamingTargetRadius` if distant props pop in on a phone.

## Phone budget (proposed, to be checked in Studio on a low-end device)

| Item | Target per district |
|---|---|
| Ambient sounds playing at once | 3 beds plus at most 2 one-offs |
| Particle emitters active | under 10, each under 20 particles on screen |
| Animated props | under 10 |
| Per-frame scripts | none; use timers or events |
| Lights per screen | a few shadowless point lights, the rest as textures |

These numbers are a starting point, not measured. Measure on a low-end phone and adjust.

## Sources

- Roblox Creator Hub, Design for performance:
  https://create.roblox.com/docs/performance-optimization/design
- DevForum, AmbientSorcery's Tutorial #1: Creating Compelling Environmental Audio:
  https://devforum.roblox.com/t/ambientsorcery%E2%80%99s-tutorial-1-creating-compelling-environmental-audio/3507022
- DevForum, Does the ParticleEmitter Rate have a significant affect on performance?:
  https://devforum.roblox.com/t/does-the-particleemitter-rate-have-a-significant-affect-on-performance/3006334
- ColorSift, How Pixar Invented the Color Script:
  https://colorsift.com/articles/pixar-color-scripts-mapping-movie-emotion
- TED, How color helps a movie tell its story:
  https://www.ted.com/ideas/how-color-helps-a-movie-tell-its-story/
- Blender Studio, Color scripting:
  https://studio.blender.org/blog/color-scripting/

## Limits of this research

- The sources on "best Roblox games" were not reached: searches turned up general
  performance and audio tutorials, not case studies of specific top games. The map list
  above is built from the Roblox guidance and audio tutorial, not from a survey of games.
- The Pixar material is about film colour scripts. The direct attention rules are drawn from
  Blender Studio's colour-scripting article and general design practice.
- Particle caps and phone budgets are unverified. They must be measured in Studio.
