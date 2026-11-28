---
title: Pocket Press
kicker: Quickstart zine
subtitle: Markdown in, a book you can fold out.
author: github.com/michael-borck/pocket-press
tagline: Write it once. Print it as a book, a zine or a deck.
footer: Pocket Press
colophon: |
  pocket-press is free and open source (MIT). It needs Python and Chrome.

  This zine is its own example: one Markdown file, built with `pocket-press build quickstart.md -f zine`.
---

# Start

## Write Markdown

One file. A few lines of settings at the top, between `---` lines: title, subtitle, tagline.

`pocket-press new mybook.md` writes a starter file.

> One file, one book.

## Pages and sections

`# Heading` starts a section. Its colour and label run along the top of every page in it.

`## Heading` starts a page, or a card in the deck.

> Two kinds of heading. That's all.

## The line

End a page with a quote line:

`> The one thing to remember.`

It sits at the foot of the page, in handwriting.

> Every page gets one line to carry.

## Build

`pocket-press build mybook.md`

You get a card deck, an A7 book, an A6 book and, if it's short enough, this zine. Add `-f a7` for just one.

> One command, four formats.

## Print and fold

**Zine:** one side, one cut, fold.

**Books:** both sides, flip on the long edge. Cut, stack by the small numbers, fold, staple.

**Cards:** one side, cut out.

> Always print at 100%.

## Keep it short

An A7 page holds about 80 words. The tool warns you when a page overflows.

Too long? Split the page, or build the A6 book.

> Short pages get read.
