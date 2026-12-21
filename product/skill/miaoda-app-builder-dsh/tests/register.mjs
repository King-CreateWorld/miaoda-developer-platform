import assert from 'node:assert/strict'
import { readFileSync, realpathSync, statSync } from 'node:fs'
import { join } from 'node:path'
import { pathToFileURL } from 'node:url'

const root = realpathSync(process.argv[2])
const read = file => readFileSync(join(root, file), 'utf8')
const pkg = JSON.parse(read('package.json'))
const plugin = await import(pathToFileURL(join(root, pkg.main)))
assert.match(read(pkg.dsh.bundle.patch), new RegExp('name: ' + pkg.name + '$', 'm'))
assert.deepEqual(plugin.inject, ['skills'])
const registrations = []
plugin.apply({ skills: { register: skill => registrations.push(skill) } })
assert.equal(registrations.length, 1)
const [skill] = registrations
assert.equal(skill.name, 'miaoda-app-builder')
assert.equal(skill.resourceBase.path, root)
assert.equal(skill.path, join(root, 'SKILL.md'))
assert.ok(skill.description.includes('秒哒'))
assert.ok(skill.content.startsWith('# 百度秒哒'))
for (const [, path] of skill.content.matchAll(/\]\(((?:scripts|references)\/[^)]+)\)/g)) {
  assert.ok(statSync(join(root, path)).isFile())
}
assert.equal(JSON.parse(read('_meta.json')).version, pkg.version)
for (const language of ['zh', 'en']) {
  assert.ok(JSON.parse(read('locale/' + language + '.json')).meta.title)
}
assert.ok(statSync(join(root, pkg.icon)).size < 256 * 1024)
