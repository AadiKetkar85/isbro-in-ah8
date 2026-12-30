# Is Bro in AH8?

A pixel-art tracker that answers one question for a group of friends: is our friend actually at his hostel?

![The map, with Lil Bro at AH8](docs/map.png)

It has a live map, a tiny sidekick who acts out whatever he is doing, an Android widget, and notifications with jokes when he arrives or leaves.

- **The map follows the real sky.** Day, sunset, night and monsoon rain, with the weather from Open-Meteo.
- **The campus cats live at their hostels.** Tap them. Tap Diana at your own risk.
- **Curie gets hungry.** If he stays in one place for over an hour, she may eat him. She always spits him out.
- **His report card.** Nights, streaks and badges, shown only if he turns it on himself.
- **Sound**, off until you turn it on.

## Only track someone who said yes

This is for a friend who knows about it, agreed to it and can stop it. Tracking someone without their consent is wrong, and in many places illegal. So these are part of the app, and should stay in any copy of it:

- **He has his own page.** Ghost mode hides him at once, for an hour, until morning or until he is back. He can delete his history himself.
- **He sets up his own phone.** Nothing is installed in secret, and the app that reports his position is visible on it.
- **Friends see little.** They get a place name, and a spot on the map only in public parts of campus. Never at home, in another hostel or off campus.
- **No trail.** Only his latest spot is kept, and it is overwritten each time.
- **Friends' own positions stay on their phones.**

## Try it

You need [Node.js](https://nodejs.org) 24 or later.

```
npm install
npm run dev
```

Open http://localhost:8787 and use the passcode `demo-passcode`. His own page is http://localhost:8787/me.html#DEMO-DEMO-DEMO. Everything in the demo is made up.

`npm test` runs the tests. The ones for the Android code need a JDK and are skipped without one.

## How it works

| Part | What it does |
|---|---|
| Traccar Client, on his phone | Sends his position to the server |
| `supabase/functions/ingest` | Turns a position into a place name, then throws most positions away |
| `supabase/functions/status` | Tells people with the group passcode where he is, and gives him his switches |
| `web/` | The map, his setup and his own page. Plain HTML, CSS and JavaScript |
| `android/` | The same pages in an app, plus the widget and the notifications |
| `art/` | Python scripts that draw the sprites. They need Pillow and numpy |

## Set up your own

### 1. Your places

The places are in `supabase/functions/_shared/config.ts`: the main place (`AH8`), the campus boundary, the public spots and the other hostels. The map is drawn from an OpenStreetMap export by `scripts/build-map.ts`. As it comes, it is the BITS Pilani Goa campus. For another campus, change both files, the jokes in `web/tracker.js` and `android/src/in/ah8/isbro/News.java`, and the names of the scenes that go with the places.

### 2. The server

Create a free [Supabase](https://supabase.com) project. Copy `supabase/functions/.env.example` to `supabase/functions/.env` and fill it in. That file holds his home and every password. Git ignores it, and it must never be shared.

```
npx supabase login
npx supabase link --project-ref YOUR-PROJECT-REF
npx supabase db push
npx supabase secrets set --env-file supabase/functions/.env
npx supabase functions deploy ingest --no-verify-jwt --use-api
npx supabase functions deploy status --no-verify-jwt --use-api
```

`--no-verify-jwt` turns off Supabase's own login check, because both functions check their own passwords.

Choose a group passcode that nobody can guess: four random words, not a joke about him. `node scripts/set-passcode.ts` changes it later.

### 3. The website

Put his name and your server's address in `web/config.js`, then publish the `web/` folder. `web/vercel.json` has the settings for Vercel, with `web` as the Root Directory.

### 4. His phone

`node scripts/make-setup.ts https://YOUR-SITE` writes his private link to `setup/bro-link.txt`. Run the `secrets set` line again so the server knows the new code, then send the link to him and nobody else. It walks him through four steps. Afterwards the same link opens his own page.

### 5. The Android app

`node scripts/build-apk.ts` builds `dist/isbro.apk`. It needs the Android SDK and a JDK, and was written on Windows. It makes a signing key the first time. Back up `android/ah8-release.jks` and the password in `.env`: without them, phones refuse updates. Raise `VERSION` in the script for every new build. The website's download button gives `web/isbro.apk`, which the script also writes. Git ignores it, so add it with `git add -f` if your site is published from Git.

On an iPhone, friends add the website to the home screen instead. The widget and the alerts with the app closed are only for Android.

## Licences

- **Code:** MIT, see [LICENSE](LICENSE).
- **Characters and animations** (`web/sprites`, `android/fun`, `art/*.png` and the icons): drawings of a real friend. They are not under the MIT licence. Please draw your own for your own group.
- **Map data:** © OpenStreetMap contributors, under the [ODbL](https://www.openstreetmap.org/copyright). Keep the credit on the map.
- **Cats:** drawn for this app after the real ones on [CAT-ALOGUE](https://sumedh-bits.github.io/cat-alogue/). Keep the credit on the map.
- **Weather:** [Open-Meteo](https://open-meteo.com). Keep the credit on the map.
- **Fonts:** Bitcount and Zen Dots. Their licences are next to them.
