# Expeditions

How far out can you get? The snake game, grown into a wilderness with no edge.

## What it is

A party of adventurers in single file is the snake; the open world is the wilderness. The
game began as Snake in [Number Go Up](https://github.com/MrJimmmySmitts/number-go-up),
which grew it into a roguelite with no borders; this repository is that game on its own,
with the cast and the words of the wilderness, and since 0.5.0 a marsh further out.

How it began, inside Number Go Up, is in [origins.md](origins.md).

Lead a party of adventurers in single file out from camp. The party is your health: every
boulder, wolf and goblin thief it runs into costs the adventurer at the back, and every ration it
picks up recruits another. There are two modes: **Explore**, the wilderness, and **Classic**, the
snake game it grew from.

It's free and offline: no accounts, servers or tracking. It runs on Windows, Linux and Android,
and inside Number Go Up as one of its Side Quests.

## The world

You lead **the party**: adventurers in single file, a leader in front. **The camp** is a calm
place where every expedition starts, and **the wilderness** round it has no edge: brambles,
boulders and vines, supply caches others left, wolves, beetles, crows, goblin thieves, and a troll
further out. From ring 4 some of it is **marsh**: pools, reeds, and lurkers under the bubbles.
Its **landmarks** each hide a chest.

The tone is an adventure, and a dare: each ring out is harder and worth more. There's no story
beyond this.

## How it plays

Set out from camp, gather rations to recruit, bash what's in the way or go round it, and reach a
new ring, harder and worth more. An expedition ends when there's no one left, or the leader walks
into the party. How far it got and the chests it opened raise the party's level for the next.

### The party

The party moves a cell at a time, the leader in front and the rest following in single
file. It waits until the first arrow key, which sets it off that way.

- **Turns are queued**, up to two ahead, so a quick double turn between moves isn't lost.
  A turn straight back, or the way it's already going, is ignored.
- **The back moves first**: the leader may step into the cell the last adventurer is
  leaving, unless the party is growing.
- **The party is its health.** Running into anything solid doesn't end the game: the
  party **stalls**, strikes the thing with its Might and loses the adventurer at the back
  (Armour may save them). A **grace window** follows (0.3 s, counted in the game core's
  fixed steps so replays stay exact). Turning in it moves the party off that way; pressing
  on, or doing nothing, **bashes again**. A thing whose health runs out breaks, and the
  party goes on. Every bash does at least 1 damage, except to a thing whose toughness is
  above the party's Might (a treasure cache, which only guards an optional reward).
- An enemy that touches the party takes the adventurer at the back, then turns away and
  rests a second, so it can't wear the party down while it sits beside it.
- A party with no one left, or whose leader walks into it, ends the game.

### Explore: the wilderness

- **No edge.** The world goes on in every way, made of 16 by 16 **chunks**. Each chunk is
  made from the run's seed and its own place, so it comes out the same whichever way the
  party comes at it, and a game replays exactly. What changes in a chunk stays changed.
- **Never sealed in.** Boulders come in clumps that never touch a chunk's edge, and a
  clump that would cut any cell off is taken back.
- **Harder further out.** A chunk's **ring** is how many chunks it is from the **camp**,
  a calm handmade chunk where every run starts. Each ring further out brings more
  enemies, then tougher ones, more boulders and fewer rations. Reaching a new ring scores
  10 and quickens the party a step (from 22 steps a move, about 5.5 cells a second, to 14).
- **Food doesn't grow back.** A chunk has its own few rations; once eaten they're gone,
  so the party keeps moving.
- **Only what is near moves**: enemies within two chunks of the leader's.
- **The view** is 24 by 16 cells and follows the leader, moving only when it comes within
  7 cells of a side or 5 of the top or bottom.

### The marsh

From ring 4, about half the wilderness is marsh, in patches three chunks across: brown ground, and
the ring says "Marsh". Pools spread across it instead of boulders, reeds slow the party, and bog
lurkers lie low between them. There are no wolves, goblins or trolls, and a little more to eat.
It's found from the run's seed like everything else, and the wilderness round it is as it was.

### Levels

The party's stats come from its level only: never picked within a run, bought or used up.
Each level above 1 raises the next of Might (damage), Armour (a quarter chance a bump
costs no one, per point), Reflex (a longer grace window), Renown (more adventurers per
ration) and Stealth (goblins notice the party later), in turn, up to each one's most.
Level 1 is a fresh party, which can still go anywhere.

On its own, the game raises the level from experience: each expedition earns a point for
each ring reached and 2 for each chest opened (Classic earns none: it has no stats).
Level 2 takes 2 experience, and each level after 2 more than the last, up to level 13,
where every stat is at its most. Number Go Up brings the character's level instead, the
cosmetics worn (as a `Worn`), and a prize box for each new ring and chest
(`boxes_earned`).

### Classic

The snake game it began as: a party on a 24 by 16 walled field, a ration at a time. It
speeds up every 4 rations, from 8 cells a second to 20; a wall or the party ends it, and
filling every cell wins it. It has its own best score.

### Records

Each mode keeps its top 10 scores, each with the day it was played. A win always pops
them up (arcadeshell's records), the new game marked and the other mode's a pick away;
any other game does if it places, so the first ten games of a mode always do, then only
the ones that make the top 10.

### The save

`save.json`: the party's experience, the mode last picked, the top 10 scores (each with its
day; an older save's best score carries on as its first) and games played in each mode, the
furthest ring ever reached and the chests opened. It's checked as it's read; a damaged one is put
aside as `save.json.damaged`, never deleted.

<!-- engine: controls -->
### Controls

- Arrow keys or WASD lead the party. In Explore, running into something costs an adventurer: turn away, or keep going to bash it. A tonic, shield or trinket helps for a few seconds. Keys open locked gates and chests. Further out, bubbles in the marsh mean something's lying low

| Control | Keys |
| --- | --- |
| Left | Left, A |
| Right | Right, D |
| Up | Up, W |
| Down | Down, S |
| Action | Enter |
| Alt | X |
| Pause | Space |

Variants: Explore, Classic.
<!-- engine: end -->

## What's in it

### The cast

| Kind | Name | What it does |
| --- | --- | --- |
| Obstacle | Supply cache | Breaks (2); may leave a ration. A treasure cache (from ring 2) is tough and worth 10 |
| Obstacle | Boulder | Unbreakable: go round |
| Obstacle | Bramble | Breaks easily (1), worth 2 |
| Obstacle | Locked gate | A key opens it; without one the party stalls, losing no one |
| Obstacle | Chest | A key opens it: 20 points and a feast |
| Obstacle | Vines | Not solid; cut through, they slow the party for a few moves |
| Obstacle | Pool | Marsh only. Never breaks: go round |
| Obstacle | Reeds | Marsh only. Not solid; pushed through, they slow the party for two moves |
| Pickup | Key | Picked up in passing, kept for the run |
| Enemy | Wolf pup | Wanders; weak (1). From ring 1 |
| Enemy | Giant beetle | Armoured (3); walks straight, turning back at anything. From ring 2 |
| Enemy | Crow | Flies to the nearest food and takes it (1). From ring 2 |
| Enemy | Goblin thief | Chases the back of the party once near enough (2). From ring 3 |
| Enemy | Troll | The boss (10): patrols, turning right at anything; takes food. From ring 4 |
| Enemy | Bog lurker | Marsh only (3). Lies low, only bubbles to see, until anyone comes within 4 cells; then it goes for them, bites, and lies low again |

### Pickups

| Pickup | Points | What it gives |
| --- | --- | --- |
| Ration | 1 | An adventurer (more with Renown) |
| Berries | 0 | An adventurer |
| Feast | 5 | Three adventurers (more with Renown) |
| Battle tonic | 1 | 8 s: bumps cost no one, and the party's Might is twice as strong |
| Shield | 1 | 12 s: blocks the next 3 blows or bumps |
| Trinket | 1 | 10 s: goblins, crows and bog lurkers keep off, busy with the shiny thing |

### Landmarks

Handmade chunks found now and then from their ring, each with a chest and the keys to
reach it: the standing boulders (from ring 2), the abandoned camp (3), the goblin warren
(4) and the troll's lair (5). The marsh has its own: the sunken shrine (5), an island with one
gated way across.

## What it's made of

<!-- engine: roles -->
### Entity: what's there

None of its own.

### Behaviour: where they go next

The engine's own: `Chase`, `Forage`, `Lurk`, `Patrol`, `Plod`, `Wander`.

### Action: what's done

None of its own.

### Effect: what's on someone for a while

None of its own.

### Rule: what's in force, told of each moment

None of its own.

### Piece: what's on the screen

None of its own.
<!-- engine: end -->

## How it looks and sounds

A light theme and a dark one, forest teal on each (`palette`). The drawing uses only the theme's
colours, so an app's own palette draws it as well. There's no sound yet.

### Drawing

Placeholders until the art comes: each adventurer a round figure, the leader ringed; each
thing a plain shape in a colour, an enemy a circle with its letter (w, B, c, g, T, L) and
dots for health still to take. Only what's in view is drawn, in an order that holds from
frame to frame (enemies last), so the phone sends little when the view or an enemy moves.

The marsh is told by its brown ground and its name beside the ring. Its pools fill their cells, so
they join up, each with a ripple; a lurker lying low is a puddle with red bubbles.

## What was decided

- **No edge** (6 December 2026). The snake had levels, each a walled room with a goal; the open
  world took their place, and the handmade rooms came back as landmarks.
- **The party is its health.** Running into something costs an adventurer, not the game.
- **Strength comes from the level alone**, never picked within a run, bought or used up. Pickups
  help for a few seconds, and a fresh party can still go anywhere.
- **Food doesn't grow back**, so the party keeps moving.
- **Every run starts at the camp.** That was open in the first design.
- **Slower and sparser** (7 December 2026). The first pace was too fast to steer and the first
  chunks too busy, so the party and its enemies were slowed and there are fewer of them.
- **Made with the engine alone** (27 December 2026). Every mechanic is the engine's: the party in
  single file, bumping and bashing, keys, pickups, how each enemy walks, land made from the seed,
  the view, the shapes and the save. The game says what's in the wilderness, where it's found and
  what a level gives. It plays as it did before in 129 recorded scenes.
- **The marsh** (27 December 2026). The first new country: a description in `wild/marsh.py`. For it
  the engine learned lands of more than one country, pools that spread, and creatures that lie low.
- **The marsh is further out, not a mode of its own** (27 December 2026), and it comes in patches,
  so an expedition goes in and out of it.
- **No entities.** That role is for distance and reach in smooth space, and here everything is a
  square away or it isn't.

## Where it stands

Version 0.5.0: everything in the design is built, on the computer and the phone, from AlloEngine's
parts alone. The wilderness and Classic play as they always have; the marsh is new.

The art is placeholders, and there's no sound.

<!-- engine: kits -->
Made with: AlloEngine, arcadekit, sketchkit, arcadeshell, trekkit.
<!-- engine: end -->

## What's next

- Art, in place of the placeholders.
- Sound. A sound pack to choose among the cosmetics waits until there are sounds.

- More country, if wanted: each is one more description, as the marsh is.
