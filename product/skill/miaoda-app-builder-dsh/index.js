import { readFileSync } from 'node:fs'
import { dirname } from 'node:path'
import { fileURLToPath } from 'node:url'

export const name = 'miaoda-app-builder'
export const inject = ['skills']

export function apply(ctx) {
  const path = fileURLToPath(new URL('./SKILL.md', import.meta.url))
  // Keep the packaged skill and the standalone SKILL.md entry identical.
  const text = readFileSync(path, 'utf8').replaceAll('\r\n', '\n')
  const header = /^---\nname: ([\w-]+)\ndescription: ([^\n]+)\n---\n/.exec(text)
  if (!header || header[1] !== name) throw new Error('Invalid Miaoda SKILL.md header')
  ctx.skills.register({
    name,
    description: header[2],
    source: 'runtime',
    path,
    resourceBase: { kind: 'directory', path: dirname(path) },
    content: text.slice(header[0].length).trim()
  })
}
