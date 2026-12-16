import pathlib
s=pathlib.Path(__file__).parent/'src';r=lambda n:(s/n).read_text()
F='https://fonts.googleapis.com/css2?family=Anton&family=Bagel+Fat+One&family=Bodoni+Moda:wght@400;600;700&family=Cherry+Bomb+One&family=Do+Hyeon&family=Gaegu:wght@400;700&family=Limelight&family=Petit+Formal+Script&family=Pinyon+Script&family=Pixelify+Sans&family=Quicksand:wght@400..700&family=Reenie+Beanie&family=Yesteryear&display=swap'
h=f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>The Memory Club</title>
<meta name="claude:search" content="The Memory Club is a dainty photobooth website that looks like a pastel tin of keepsakes. People pick one of five booths (sweet, vintage, Seoul studio, aquarium with real goldfish, magazine cover), pose for the camera or use their own photos, decorate the strip with charms, frames and lettering, arrange it in a tin case, scrapbook, reel viewer or fridge door, then save or print it.">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#FBD9E3">
<meta name="description" content="A photobooth in your browser. Pick a booth, strike your poses, decorate the strip and print it.">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect x='7' y='1' width='18' height='30' rx='2' fill='%23F79BB6'/%3E%3Cg fill='%23FFF9EE'%3E%3Crect x='10' y='4' width='12' height='7'/%3E%3Crect x='10' y='13' width='12' height='7'/%3E%3Crect x='10' y='22' width='12' height='6'/%3E%3C/g%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="{F}">
<style>
{r("style.css")}</style></head><body>
{r("body.html")}<script>
{{
{r("art.js")}
{r("frames.js")}
{r("app.js")}
}}
</script></body></html>
'''
o=pathlib.Path(__file__).parent/'dist';o.mkdir(exist_ok=True);(o/'index.html').write_text(h);print(len(h))
