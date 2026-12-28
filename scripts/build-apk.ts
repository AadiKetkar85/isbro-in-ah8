// Builds dist/isbro.apk from web/ and android/ with the Android SDK's own tools: node scripts/build-apk.ts
// The signing key and its password stay in android/ah8-release.jks and .env, both git-ignored. Back them up:
// a phone accepts an update only when it is signed with the same key.
import { execFileSync } from 'node:child_process'
import { randomBytes } from 'node:crypto'
import { appendFileSync, cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

const VERSION = 1                                        // raise this for every APK you hand out
const root = join(import.meta.dirname, '..'), app = join(root, 'android'), out = join(app, 'build'), dist = join(root, 'dist')
const sdk = process.env.ANDROID_HOME ?? join(process.env.LOCALAPPDATA ?? '', 'Android/Sdk')
const newest = (folder: string) => readdirSync(folder).sort((a, b) => a.localeCompare(b, undefined, { numeric: true })).at(-1)!
const tools = join(sdk, 'build-tools', newest(join(sdk, 'build-tools')))
const platform = join(sdk, 'platforms/android-36/android.jar')
const adoptium = 'C:/Program Files/Eclipse Adoptium'
const jdk = join(process.env.JAVA_HOME ?? join(adoptium, newest(adoptium)), 'bin')
const run = (cmd: string, args: string[], env: Record<string, string> = {}) =>
  execFileSync(cmd, args, { stdio: ['ignore', 'pipe', 'inherit'], env: { ...process.env, ...env } }).toString()

const envFile = join(root, '.env'), key = join(app, 'ah8-release.jks')
let password = /^ANDROID_KEY_PASSWORD=(.+)$/m.exec(existsSync(envFile) ? readFileSync(envFile, 'utf8') : '')?.[1].trim()
if (!existsSync(key)) {
  if (!password) {
    password = randomBytes(24).toString('hex')
    appendFileSync(envFile, `\n# Password of the Android signing key, android/ah8-release.jks\nANDROID_KEY_PASSWORD=${password}\n`)
  }
  run(join(jdk, 'keytool'), ['-genkeypair', '-keystore', key, '-alias', 'ah8', '-keyalg', 'RSA', '-keysize', '3072', '-validity', '10000',
    '-dname', 'CN=AH8 Tracker', '-storepass:env', 'KEY_PASS'], { KEY_PASS: password })
}
if (!password) throw new Error('ANDROID_KEY_PASSWORD is missing from .env')

rmSync(out, { recursive: true, force: true })
for (const d of ['assets/web', 'gen', 'classes', 'dex']) mkdirSync(join(out, d), { recursive: true })
mkdirSync(dist, { recursive: true })
// The vercel files and the download are for the website.
cpSync(join(root, 'web'), join(out, 'assets/web'), { recursive: true, filter: (f) => !/vercel|\.apk$|\.webmanifest$|icon-\w+\.png$/.test(f) })
cpSync(join(app, 'fonts'), join(out, 'assets/fonts'), { recursive: true })
cpSync(join(app, 'fun'), join(out, 'assets/fun'), { recursive: true })

// web/config.js is the one place for his name and the server. The app gets both from here.
const { name, server } = new Function(readFileSync(join(root, 'web/config.js'), 'utf8') + '; return CONFIG')() as { name: string; server: string }
mkdirSync(join(out, 'gen/in/ah8/isbro'), { recursive: true })
writeFileSync(join(out, 'gen/in/ah8/isbro/Config.java'), `package in.ah8.isbro;\nfinal class Config { static final String NAME = ${JSON.stringify(name)}, SERVER = ${JSON.stringify(server)}; }\n`)
run(join(tools, 'aapt2'), ['compile', '--dir', join(app, 'res'), '-o', join(out, 'res.zip')])
run(join(tools, 'aapt2'), ['link', '-I', platform, '--manifest', join(app, 'AndroidManifest.xml'), '--java', join(out, 'gen'),
  '--min-sdk-version', '26', '--target-sdk-version', '36', '--version-code', String(VERSION), '--version-name', `1.${VERSION}`, '-o', join(out, 'app.apk'), join(out, 'res.zip')])
const java = (dir: string): string[] => readdirSync(dir, { recursive: true, encoding: 'utf8' }).filter((f) => f.endsWith('.java')).map((f) => join(dir, f))
run(join(jdk, 'javac'), ['-Xlint:-options', '-source', '11', '-target', '11', '-classpath', platform, '-d', join(out, 'classes'), ...java(join(app, 'src')), ...java(join(out, 'gen'))])
const classes = readdirSync(join(out, 'classes'), { recursive: true, encoding: 'utf8' }).filter((f) => f.endsWith('.class')).map((f) => join(out, 'classes', f))
run(join(jdk, 'java'), ['-cp', join(tools, 'lib/d8.jar'), 'com.android.tools.r8.D8', '--release', '--min-api', '26', '--lib', platform, '--output', join(out, 'dex'), ...classes])
// Not with aapt2 -A: on Windows it stores the names with backslashes, and Android then can't find the pages.
run(join(jdk, 'jar'), ['uf', join(out, 'app.apk'), '-C', join(out, 'dex'), 'classes.dex', '-C', out, 'assets'])
run(join(tools, 'zipalign'), ['-f', '-p', '4', join(out, 'app.apk'), join(out, 'aligned.apk')])
const apk = join(dist, 'isbro.apk')
run(join(jdk, 'java'), ['-jar', join(tools, 'lib/apksigner.jar'), 'sign', '--ks', key, '--ks-key-alias', 'ah8', '--ks-pass', 'env:KEY_PASS', '--out', apk, join(out, 'aligned.apk')], { KEY_PASS: password })
rmSync(apk + '.idsig', { force: true })
cpSync(apk, join(root, 'web/isbro.apk'))             // what the website's "Get the Android app" link gives
const raw = readFileSync(apk, 'latin1')
for (const f of readdirSync(join(out, 'assets'), { recursive: true, encoding: 'utf8', withFileTypes: true }).filter((f) => f.isFile())) {
  const name = join(f.parentPath, f.name).slice(out.length + 1).replaceAll('\\', '/')
  if (!raw.includes(name)) throw new Error(`${name} is missing from the APK`)
}
console.log(run(join(jdk, 'java'), ['-jar', join(tools, 'lib/apksigner.jar'), 'verify', '--verbose', apk]).split('\n').slice(0, 4).join('\n'))
console.log(run(join(tools, 'aapt2'), ['dump', 'badging', apk]).split('\n').filter((l) => /^(package|uses-perm|application-label:|launchable|minSdk|targetSdk|sdkVersion)/.test(l)).join('\n'))
