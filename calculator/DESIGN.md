# System design (draft)

An original calculator: a desktop app first, then firmware for an ARM Cortex-M7.
Written in Rust, with a Slint interface. The Python code in this folder is a
throwaway demo of the ideas.

## Goals

- Do what a graphing calculator does, and explain its work step by step
- Run the same math code on a computer and on the device
- Never crash or freeze on a hard problem
- Be a clear portfolio project

Own code, look and icons. No TI firmware, artwork or third-party programs.

## Parts

```
calc-core    math: parse, simplify, solve, calculus, steps       no_std + alloc
calc-graph   turns functions into points, handles zoom and pan   no_std + alloc
calc-ui      Slint screens, shared by both apps
app-desktop  window, keyboard, files
app-device   screen driver, key matrix, flash storage, power
```

Dependencies point one way: the apps use `calc-ui`, which uses `calc-graph` and
`calc-core`. `calc-core` knows nothing about screens or hardware.

The front door of the core is small:

```rust
fn evaluate(session: &mut Session, input: &str, budget: Budget)
    -> Result<Answer, CalcError>;
```

`Session` holds variables, `Answer` holds the result and its steps, and `Budget`
caps memory and work.

## Math engine

This is the largest and hardest part.

| Piece | Approach |
|---|---|
| Parser | Hand-written; also a good first Rust exercise |
| Expressions | A tree stored in one arena (a `Vec` with index links), easy to limit and free |
| Numbers | Exact fractions of big integers, plus `f64` for approximations |
| Simplify | A fixed list of rules, applied until nothing changes |
| Derivatives | The standard rules; each rule records a step |
| Integrals | Table, substitution, parts, partial fractions; says so when it cannot |
| Solving | Linear, quadratic, factoring, then numeric |

Full computer algebra is a very deep subject. We grow it in small steps, with a
test for each rule. The Python demo can check answers.

## Screen and keys

- Screens: calculate, graph, table, then matrices, statistics, settings
- Slint markup describes the screens; Rust supplies the data
- Every action works from keys alone, because the device may have no touch screen
- Graphs are drawn into an image that Slint shows
- On the device, Slint draws in software and can render line by line to save memory
- Long calculations must be cancellable with a key

Pick the device screen size early (for example 320x240) and design for it.

## Device

| Item | Starting assumption |
|---|---|
| Chip | STM32H7, Cortex-M7 |
| Target | `thumbv7em-none-eabihf` |
| Hardware layer | Embassy |
| Flashing and debugging | probe-rs |
| Memory | Fixed-size heap; running out is an error message, not a crash |

## Licensing (decide before publishing)

Slint's royalty-free license does not cover embedded devices. For firmware the
choices are GPLv3 (share the source) or a paid commercial license. GPLv3 suits a
public portfolio project. Check the current terms:
https://github.com/slint-ui/slint/blob/master/LICENSE.md

## Stages

Each stage ends with something that runs.

1. Parser and exact arithmetic, used from the terminal
2. Variables, simplify, derivatives with steps
3. Slint desktop app: calculate screen
4. Graph screen
5. Solving and integrals
6. Check the core builds for the Cortex-M7, then measure memory use
7. Matrices, statistics, table
8. Development board: screen, keys, storage

Stage 6 can be tried early with an empty core, to catch problems while they are cheap.

## Open questions

- Which features from the TI software matter most? (feature review on Windows)
- Screen size and key layout
- Project name
- Whether the calculator gets its own repository
