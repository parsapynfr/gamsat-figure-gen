# Real historical cartoons (public domain)

Use these for visual detail, posture, expression, or when the user asks for "real" or "historical" cartoons. Try the
three sources in order.

## 1 The bundled library (works offline; use this first)

| id | what it shows | themes | artist, year |
|---|---|---|---|
| `waiting-room` | two healthy ladies meet at the doctor's | medicine, manners, class | du Maurier, 1897 |
| `common-room` | three sleepy dons with wine | education, work | du Maurier, 1897 |
| `guest-of-honour` | hostess instructs a reluctant host | manners, class, power | du Maurier, 1897 |
| `wrong-side-up` | visitor praises an upside-down picture | art, manners | du Maurier, 1897 |
| `nature-versus-art` | a baby upstages a painter | art, family, human nature | du Maurier, 1897 |
| `true-blue` | a politician explains his vote | politics, human nature | du Maurier, 1897 |
| `heavenly-music` | guest praises music she disliked | art, manners | du Maurier, 1897 |
| `decently-dressed` | footman and clergyman among guests | class, manners, art | du Maurier, 1897 |
| `school-inspector` | inspector questions a class | education, power | Keene, 1881 |
| `reading-the-will` | a family listens to a lawyer (no caption) | money, family, human nature | Gibson, 1896 |
| `two-geniuses` | two odd haircuts | human nature, art | May, 1896 |
| `banquet-waiters` | waiters assess famous diners | class, art, work | May, 1897 |
| `sending-in-day` | artist argues with a doorman | art, power | May, 1897 |
| `i-play-hamlet` | an actor takes offence | art, human nature | May, 1902 |
| `any-work` | a loafer asks a foreman for work | work, class | May, 1902 |
| `christmas-dinner` | hungry man greets a diner | class, money, manners | May, 1894 |
| `look-intelligent` | a guest explains his silence | manners, human nature | May, 1900 |
| `genial-doctor` | doctor laughs with a thin patient | medicine, human nature | May, 1901 |

1. Choose an id that suits the request and hasn't been used in this chat.
2. **Open `$SKILL_DIR/library/<id>.jpg` with your image viewer before writing anything.** Then read its entry:
   `grep -A 30 '"id": "<id>"' $SKILL_DIR/library/index.json`. `details` lists facts confirmed by eye. If you can't view
   images, rest visual questions only on `details` and say so.
3. Write 2–4 **original** questions, at least one tagged `visual detail` that the caption alone can't answer.
   Never ask who the artist was or about history the context line doesn't give.
4. Spec: `"format": "IM", "image": {"library": "<id>"}`. The context, caption and credit are filled in.

## 2 The user's own picture
A cartoon they upload (under `/mnt/user-data/uploads/`) works as `"image": {"path": …, "credit": …}` for their own
practice. View it first. If it is still in copyright, use it only in this chat: don't redraw it.

## 3 A web search (last)
claude.ai's sandbox usually blocks image downloads, and some archives refuse scripts. If one refuses, don't work around it.
- **Project Gutenberg** (gutenberg.org): illustrated books by *Punch* and *Life* artists, one named artist per book.
- **Library of Congress, Prints & Photographs** (loc.gov/pictures): look for "No known restrictions on publication".
- **Wikimedia Commons**: categories for *Punch*, *Puck* and *Judge* magazines; read the licence box.
- **Internet Archive** (archive.org): scanned volumes of *Punch* and *Puck*.
- **Trove** (trove.nla.gov.au): Australian newspapers and *The Bulletin*.

Use an image only if it was published **before 1929** and its named artist died **more than 70 years ago**. The first
clears the US, the second Australia and the UK. If either is unclear, don't use it. If you can't download it, show it with
your image-search tool, or link the source page and ask the user to upload it. Credit:
`Artist, "Title", Publication, date. Source, identifier. Public domain.`

Old cartoons can carry racist or sexist caricature. Skip those unless the user specifically wants to study that history.
