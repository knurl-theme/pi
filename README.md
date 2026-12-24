# Knurl for pi

Mid-century modernism for the working desk. Themes for [pi](https://pi.dev), the coding agent, in light and dark.

[![pi in Knurl Poster, light and dark](https://knurl-theme.github.io/pi/readme.webp)](https://knurl-theme.github.io/#pi)

[See all four themes](https://knurl-theme.github.io/#pi)

## Install

```sh
pi install git:github.com/knurl-theme/pi
```

Then open `/settings`, select **Theme**, and choose one for light and one for dark. Or set both in `~/.pi/agent/settings.json`, light first:

```json
{
  "theme": "knurl-poster-light/knurl-poster-dark"
}
```

pi follows your terminal between them. Run `pi update --extensions` to get new versions.

pi colors its text and panels and leaves the background to your terminal, so use a Knurl theme there too: [Ghostty](https://github.com/knurl-theme/ghostty#install) and [Rex](https://github.com/knurl-theme/ghostty#rex) have one.

pi draws its own cursor in the text color. To use your terminal's cursor instead, which is orange in Knurl, turn on **Show hardware cursor** in `/settings`.

## Themes

Poster, Brass, Enamel and Patina, named `knurl-poster-light`, `knurl-poster-dark` and so on. Each theme's main color is used for keywords, links and the selected item. Your messages and the tools' panels are gray, a failed tool's panel has a red tint, and the other code colors are the same in all four.

## Develop

Edit the files in `src` and run `python3 build.py`. The colors come from the [Knurl palette](https://github.com/knurl-theme/palette), so change them there. GitHub rebuilds the themes from the palette and publishes the release.

## License

[MIT](LICENSE)
