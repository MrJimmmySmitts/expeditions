# Expeditions: how it began

Before Expeditions was a game of its own, it was designed and built inside
[Number Go Up](https://github.com/MrJimmmySmitts/number-go-up), in that app's `docs/tavern-games.md`. These
are its sections from there, moved here unchanged on 2026-12-10 as the game's history.
Names and paths in them are the app's at the time. What the game is now is
[design.md](design.md).

## Snake (built)

Now **Expeditions**, a game of its own in
[expeditions](https://github.com/MrJimmmySmitts/expeditions): the open world below as a
party of adventurers in the wilderness, with the classic beside it and party levels; the
app imports it, with the character's level as the party's
([town-square.md](town-square.md), phase 5d). What follows is how it was built here.

A 24 by 16 grid with walls. The snake starts three cells long in the middle and waits for
the first arrow key, which sets it off that way (any way but straight back). An apple
scores a point and grows it a cell; a new apple appears on a free cell. It moves 8 cells a
second at first and one step faster every 4 apples, up to 20 a second. A wall or its own
body ends the game; filling every cell wins it.

- **Turns are queued**, up to two ahead, so a quick double turn between moves (a U-turn
  into the next row) isn't lost. A turn straight back, or the way it's already going, is
  ignored.
- **The tail moves first**: the head may move into the cell the tail is leaving, unless
  the snake is growing.

## Snake's next version (built)

Built here, then moved with Snake into
[expeditions](https://github.com/MrJimmmySmitts/expeditions) (phase 5d of the Town
Square), where it grew into the open world: the modules named below
(`numbergoup/games/snake_levels/` and the rest) are gone from the app. The app's side is
`numbergoup/shelf/snake`. What follows is the design as it was decided.

Levels bring in **enemies and obstacles**, and the snake gets **stats and abilities** that
change how it meets them. The classic game stays as a mode of its own.

Decided (2026-12-05):

- **Length is health.** Anything solid has health. When the head runs into it, the snake
  **stalls** (it doesn't die), loses length, and does its Bite damage to the thing.
- **A grace window** follows each bump: a fixed time (about 300 ms, the same at any
  speed), counted in the game core's fixed steps so replays stay exact. Turning away in
  the window moves the snake off that way. Pressing on, or **doing nothing, keeps
  bashing**: more damage dealt, more length lost. When the thing's health reaches zero it
  breaks and the snake moves on.
- **A snake that runs out of length** ends the game.
- In a stall, pressing the way the snake already faces means "bash again" (otherwise it
  is ignored, as now).
- **Chip damage and optional gates.** Every bash does at least 1 damage, so anything on
  the way through a level can be broken; a low Bite only costs more length (rule 4).
  Some things also have a **toughness**: a Bite below it does nothing to them. Those
  guard only optional rewards (a shortcut, a treasure crate), never the way forward.
  Unbreakable things (stones) are walls, so every level leaves a way round them.
- **The score is a mix**: points for each apple eaten, each enemy beaten (more for a
  tougher one) and each level cleared, and on clearing a level a **bonus for the length
  left**. So length spent bashing is score given up: going round is often worth it.
  Starting numbers, to be tuned by playing: an apple 1, an enemy its health, a level 10,
  and 1 for each cell left.
- **The snake's stats come from Hearth level only**: lasting, never picked within a run
  and never bought. Doing Hearth tasks is how the snake gets stronger. The ideas so far:
  Bite (damage), Hide (length lost per bump), Reflex (a longer window), Appetite (growth
  per apple), Nerve (enemies notice it later). At Hearth level 1 every level can still be
  cleared (rule 4); which stat rises at which level is still to work out.

- **No power-ups from tasks.** Hearth level alone makes the snake stronger: no one-off
  items such as a Battering Ram or a Patch. With nothing bought or used up, one best
  score is enough (no separate Classic and Kitted bests).
- **An enemy touching the body** (not the head) **bites off a cell**: the snake is one cell
  shorter, taken from the tail so it never splits. The enemy then turns away and can't
  bite again for a moment, so it can't chew the snake down while it sits beside it.

- **The starting cast**, household things for Hearth, drawn as placeholders (a shape and
  a colour each, with pips for health) until the art comes:

  | Kind | Name | What it does |
  |---|---|---|
  | Obstacle | Crate | Breaks; may drop an apple |
  | Obstacle | Stone | Unbreakable: a wall to go round |
  | Obstacle | Dust pile | Breaks easily into crumbs worth points |
  | Obstacle | Locked door | Opens after a number of apples |
  | Obstacle | Cobweb | Not solid; slows the snake for a moment |
  | Enemy | Dust bunny | Wanders at random; weak |
  | Enemy | Beetle | Armoured; walks in straight lines, turning at walls |
  | Enemy | Moth | Flies to the nearest apple and takes it |
  | Enemy | Mouse | Chases the tail and bites it |
  | Enemy | Robot vacuum | The boss: patrols a loop, takes apples, tough |

  Enemies move on the grid with the game's seeded randomness, so a game replays exactly.
  Health and toughness are numbers to tune by playing.

- **Levels: handmade, then generated.** A level is a board, a cast and a goal (eat a
  number of apples, beat every enemy, or reach the door). A short handmade series (about
  five) brings in the cast one thing at a time, ending with the robot vacuum; after it,
  rooms are generated from the cast with the game's seeded randomness, harder as the run
  goes on, without end. A generated room always leaves a way round its stones.

- **Rewards are cosmetic loot boxes**, earned only by playing: never bought, with coin
  or money. A box opens into one cosmetic for Snake, of a rarity from Common to Legendary
  (the same five as tasks), with the odds shown openly. A cosmetic already owned turns
  into **shards**, and shards buy a cosmetic of the player's choosing, so no one chases
  one item for ever. Snake's slots: body skin, head, apple, board theme, trail, crash
  animation (a sound pack waits until there are sounds to choose). Each cosmetic is a placeholder (a coloured swatch with a name,
  slot and rarity) in a catalogue, until artists draw them. Boxes opened and cosmetics
  owned are ledger rows like the Taproom's, worked out rather than stored, so they sync.

Being built, in steps:

1. **The rules** (done): `numbergoup/games/snake_levels/`, toolkit-free and tested. The
   stats from a Hearth level (`stats`: each level above 1 raises the next of Bite, Hide,
   Reflex, Appetite and Nerve in turn, up to each one's most), the cast (`things`), five
   handmade rooms drawn as text maps (`rooms`: Crates, Dust bunnies, Stones, Moths and
   mice, The robot vacuum), generated rooms after them (`generate`), the enemies' moves
   (`enemies`) and the game (`game`). A run starts 6 long, at the first room; a new room
   lays the snake out 3 cells long and it grows into the rest. A grace window is 0.3 s,
   and each point of Reflex adds 0.1 s. Each point of Hide is a quarter chance that a
   bump costs nothing. Running into itself still ends the game, as in the classic,
   but a stalled snake can't turn back into its neck, even after turning into something
   (it faces the way it bumped, so the way it came is read from its body).
2. **On screen** (done): Classic and Levels are Snake's two variants, picked above the
   board on the computer and the phone like Minesweeper's difficulties (`snake_levels.modes`),
   each with its own best; Snake's games noted before it had variants count as Classic's
   (`arcade.scores.FIRST_VARIANT`). `drawing/snake_levels` draws a line above the board
   (the level and room, the goal so far, the length) and the cast as placeholders: stones
   grey, crates amber (a treasure crate purple), doors red until open then green, dust a
   small dot, cobwebs a cross; each enemy a circle with its letter (b, B for a beetle, m,
   r for a mouse, V), ringed red while it rests; dots under anything with more than 1
   health. The cell the snake is stalled on is outlined red and its head amber. Until
   step 3 every run plays as Hearth level 1. The frame benchmark has a `snake levels` case.
3. **Hearth's level** (done): every game is now made from a seed, a variant and the level
   of its stat (`ArcadeService.stat_level`, from the XP earned; the companion's
   `stat_level` on the phone), read afresh for each new game. Only Snake's levels use it
   yet: Hearth's level gives the snake its stats. A line under the board says what Hearth
   gives ("Hearth 3: Bite +1 · Hide +1", or the plain snake at level 1).
4. **Cosmetic loot boxes** (done): each room cleared in Snake's levels earns a box
   (Classic earns none). `games/prizes/catalogue` holds 22 placeholder cosmetics for
   Snake (a name, a slot, a rarity and a colour) across six slots: body, head, apple,
   board, trail and crash. A box's odds, shown in the window: Common 60%, Uncommon 25%,
   Rare 10%, Epic 4%, Legendary 1%; a rarity Snake has none of gives the nearest rarer
   one. A duplicate turns into shards (1, 2, 5, 10 or 25 by rarity), and a cosmetic costs
   five times that (5 to 125). `games/prizes/collection` works out the boxes waiting,
   what's owned, the shards and what's worn from the ledger's `prizes` entries (`box`,
   `open`, `buy`, `wear`), checking each, since they come from other devices too; two
   devices opening the same box before they sync each get one. `service/prizes` adds the
   entries (each after the last, so wearing then taking off keeps its order). A
   **Prizes** button beside the game (with the boxes waiting) opens the window on the
   computer and a pop-up on the phone: open a box, see what it held, and Wear, Take off
   or Buy each cosmetic. Games are now made with a `Player` (the stat's level and what's
   worn); `drawing/snake_look` draws both of Snake's variants in what's worn, from the
   next game. A worn board is softened into the theme so the cells still read.

Still open (ideas from 2026-12-05; nothing chosen yet):

- **Where a run starts**: always at level 1, or at the furthest level reached (sessions
  are short). The open world below may settle it: a run always starts at the den.

## Snake's open world (built)

Decided (2026-12-06): Snake's levels become a roguelike. Bumping, the grace window,
length as health, Hearth's stats, the cast and the prizes stay; the board, the goals and
what lies about change.

- **The grid has no borders.** The world goes on in every way, made of 16 by 16
  **chunks**. Each chunk is made from the run's seed and its own place, so it doesn't
  matter which way the snake comes at it, and a game replays exactly. What changes in a
  chunk (a crate broken, an apple eaten, an enemy moved) stays changed for the run.
- **Never sealed in.** Stones come in clumps and never touch a chunk's edge, so every
  chunk's edge is open and joins its neighbours'; a chunk is made again without a clump
  that would cut any of it off.
- **Harder further out.** A chunk's **ring** is how many chunks it is from the start
  (the larger of across and down). The start is the **den**, a calm handmade chunk;
  each ring further out brings more enemies, then tougher ones (bunnies first, then
  moths and beetles, then mice, then the odd robot vacuum), more stones and fewer
  apples. The snake quickens with the furthest ring it has reached.
- **Food doesn't grow back.** A chunk has its own few apples (and a crate may drop one);
  once eaten they're gone, so staying put slowly costs length, and the run moves out.
  No hunger: length is lost only to bumps and bites.
- **Only what is near moves.** Enemies move only within two chunks of the one the head
  is in (the view and a margin); further off the world waits. The work each step stays
  the same however far the run has gone.
- **A run is how far out you get.** No rooms or goals: the score is apples, things
  beaten, and 10 for each new ring reached. It ends as before: no length left, or
  running into itself.
- **Pickups are timed.** Besides apples (and bread crusts and golden apples, which only
  add length and points), pickups give a short effect, never one for the whole run:
  Hearth stays the only lasting strength. A chilli (bumps cost nothing and bite twice
  as hard), a thimble (the next bites or bumps are blocked), cheese (mice and moths go
  for it instead). Keys open locked doors and chests.
- **Landmarks** take the place of the handmade rooms: set pieces at certain rings (the
  robot vacuum's lair) with a chest. A **prize box** for each new ring reached and each
  chest opened, instead of each room cleared.
- **It replaces Levels.** The open world is Snake's main mode; Classic stays as a mode
  of its own. Levels' bests count as the open world's.

Being built, in phases:

1. **The world's rules** (done), toolkit-free and tested: the snake's own rules split out of the
   levels' game so both can use them (`crawl`), the den and chunk maps (`maps`), chunks
   made by ring with the way-through check (`chunks`), the world keeping what changed
   (`world`), and the game on it (`roam`): apples only, enemies near the head, rings
   scored. A run starts 6 long in the den, at 22 steps a move (about 5.5 cells a
   second), one fewer for each new ring down to 14. A chunk has 1 or 2 crates, up to 1
   dust pile, and from ring 2 up to 1 cobweb and the odd treasure crate; 3 or 4 apples
   in ring 1, one fewer every two rings, down to 1 or 2; up to 1 enemy in rings 1 and 2,
   one more every three rings after (at most 3): bunnies from ring 1, moths and beetles
   from 2, mice from 3, and a robot vacuum in about one chunk in ten from ring 4.
   (Slowed and thinned out on 2026-12-07: the first pace, 14 steps down to 8, was too
   fast to steer, and the first spawns too busy; enemies now take half as long again
   between moves.)
2. **On screen** (done): a view of 24 by 16 cells (`view`) follows the head, moving only
   when the head comes within 7 cells of a side or 5 of the top or bottom, and then just
   enough. Enemies move within two chunks of the head's (one was too few: the view could
   reach a chunk that wasn't moving). `drawing/snake_levels` draws only what's in view,
   with the ring, the furthest ring and the length above it; the chequer stays with the
   screen and the cast is drawn in an order that holds, enemies last, so the phone sends
   little when the view or an enemy moves. **Explore** (the open world) and Classic are
   Snake's variants, Explore first; it keeps Levels' key, so Levels' bests are its own. A
   box for each new ring reached. The old rooms, goals, room generator and levels game
   are gone (the handmade rooms come back as landmarks in phase 4). The frame benchmark
   has `snake explore` (0.21 KB a frame) and `snake explore sliding`, the view moving every
   frame, far past real play (3.3 KB).
3. **Pickups** (done): food is a pickup by cell (`pickups`), and the timed ones give an
   effect counted down a step at a time (`effects`). An apple is 1 point and a cell
   (more with Appetite); a bread crust a cell and no points; a golden apple 5 points
   and 3 cells (more with Appetite). A chilli (8 s) makes bumps cost nothing and the
   Bite twice as hard (a plain snake can break treasure with it); a thimble (12 s)
   blocks the next 3 bites or bumps; cheese (10 s) keeps mice and moths off the snake.
   Each treat is 1 point, and eating one again starts it afresh. A chunk has 0 or 1
   crust (one more from ring 4); a chilli or thimble in about one chunk in five from
   ring 2, cheese from ring 3, and a golden apple in about one in seven from ring 3.
   Moths and the vacuum go for any pickup. The line under the view shows the effects
   on and their seconds (and a thimble's blocks) in place of Hearth's stats.
4. **Landmarks, keys and chests** (done): four handmade chunks (`landmarks`), each with
   one chest and the keys to reach it inside: the stone garden (from ring 2, a walled
   garden with a door), the pantry (from 3, a chest boxed in by crates, its key among
   cobwebs), the mouse hole (from 4, a door within a door, with mice) and the robot
   vacuum's lair (from 5, a walled hall it patrols). From its ring, a chunk is a
   landmark about one time in eight, chosen with its own randomness, so the other
   chunks are made as before. A key is picked up in passing and kept for the run;
   running into a locked door or chest with one uses it and opens it, and without one
   the snake stalls but loses nothing. A chest is 20 points, leaves a golden apple and
   earns a box. Enemies no longer step onto anything (a key or a cobweb would have gone
   under them). The keys held show beside the furthest ring.
