# Optional mode: authentic historical cartoons (public domain)

Use when the user asks for "real", "authentic" or "historical" cartoons. Real editorial cartoons published
**before 1929** are public domain in the US (and generally in Australia/UK when the artist died more than 70 years
ago).

## Where to look (needs web access)
- **Library of Congress, Prints & Photographs** — loc.gov/pictures; search e.g. `editorial cartoon 1912 suffrage`.
  Each record states "No known restrictions on publication" when free to use; record the call number (LC-…).
- **Wikimedia Commons** — categories such as *Puck (magazine) cartoons*, *Punch (magazine) cartoons*,
  *Judge (magazine)*, *Political cartoons of the United States*. Check the licence box says "Public domain".
- **Internet Archive** — scanned volumes of *Punch* (1841–1928), *Puck*, *The Bulletin* (Sydney, pre-1929).
- **Trove (National Library of Australia)** — digitised Australian newspapers and *The Bulletin*.

## Rules
1. Only use an image whose source page states public domain or no known restrictions, and whose publication year
   is before 1929. If either is unclear, do not use it.
2. Try to download it into `$WORK`. claude.ai's sandbox usually blocks image hosts. If the download fails, show
   the cartoon with your image-search tool if you have one (say which result to use), always give the source page
   link and full citation, and write the questions in the chat. If no image can be shown, ask the user to upload it
   (it appears under `/mnt/user-data/uploads/`). Use that file as the spec's `image.path` (the script converts it to
   greyscale) and give the citation as `image.credit`:
   `Artist (if known), "Title", Publication, date. Source, identifier. Public domain.`
3. Write **original** questions. The cartoon is the stimulus; everything else is yours.
4. Give a one-line context sentence (what was being debated at the time).
5. Old cartoons can carry racist or sexist caricature. Skip those unless the user specifically wants to study
   that history, and never use them as a light-hearted unit.
6. In a chat without web access, say so and offer an original cartoon instead.

Spec: use `"format": "IM"` (or K1 with an `image` entry), `"image": {"path": …, "credit": …}`.
