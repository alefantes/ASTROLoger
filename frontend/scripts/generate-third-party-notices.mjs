import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const START_MARKER = '<!-- BEGIN GENERATED NPM INVENTORY -->'
const END_MARKER = '<!-- END GENERATED NPM INVENTORY -->'

const scriptDir = path.dirname(fileURLToPath(import.meta.url))
const repositoryRoot = path.resolve(scriptDir, '..', '..')
const lockPath = path.join(repositoryRoot, 'frontend', 'package-lock.json')
const noticeTargets = [
  {
    path: path.join(repositoryRoot, 'Licenses', 'THIRD_PARTY_NOTICES.md'),
    heading: '### Exact Locked npm Inventory',
    description: [
      'Generated from `frontend/package-lock.json`. This inventory includes direct,',
      'transitive, development, optional platform, and nested package entries. Do not',
      'edit this table manually; run `npm run notices:update` in `frontend/`.',
    ],
    columns: '| Package | Resolved version | License identifier |',
  },
  {
    path: path.join(repositoryRoot, 'Licenses', 'THIRD_PARTY_NOTICES_RU.md'),
    heading: '### Точный инвентарь npm из lock-файла',
    description: [
      'Сгенерировано из `frontend/package-lock.json`. Инвентарь включает прямые,',
      'транзитивные, dev-, опциональные платформенные и вложенные записи пакетов.',
      'Не редактируйте таблицу вручную; выполните `npm run notices:update` в `frontend/`.',
    ],
    columns: '| Пакет | Зафиксированная версия | Идентификатор лицензии |',
  },
]

function packageName(lockPathKey) {
  const nestedName = lockPathKey.split('node_modules/').at(-1)
  const parts = nestedName.split('/')
  return nestedName.startsWith('@') ? parts.slice(0, 2).join('/') : parts[0]
}

const lock = JSON.parse(fs.readFileSync(lockPath, 'utf8'))
const rows = Object.entries(lock.packages ?? {})
  .filter(([lockPathKey]) => lockPathKey.startsWith('node_modules/'))
  .map(([lockPathKey, metadata]) => ({
    name: packageName(lockPathKey),
    version: metadata.version ?? 'UNKNOWN',
    license: metadata.license ?? 'UNKNOWN',
  }))
  .sort(
    (left, right) =>
      left.name.localeCompare(right.name) ||
      left.version.localeCompare(right.version),
  )

let hasOutdatedNotice = false

for (const target of noticeTargets) {
  const inventory = [
    START_MARKER,
    target.heading,
    '',
    ...target.description,
    '',
    target.columns,
    '| --- | ---: | --- |',
    ...rows.map(
      ({ name, version, license }) => `| ${name} | ${version} | ${license} |`,
    ),
    END_MARKER,
  ].join('\n')

  const current = fs.readFileSync(target.path, 'utf8')
  const start = current.indexOf(START_MARKER)
  const end = current.indexOf(END_MARKER)

  if (start === -1 || end === -1 || end < start) {
    throw new Error(
      `Generated npm inventory markers are missing or malformed in ${target.path}`,
    )
  }

  const lineEnding = current.includes('\r\n') ? '\r\n' : '\n'
  const next =
    current.slice(0, start) +
    inventory.replaceAll('\n', lineEnding) +
    current.slice(end + END_MARKER.length)

  if (process.argv.includes('--check')) {
    if (next !== current) {
      console.error(
        `${path.basename(target.path)} is out of date; run npm run notices:update`,
      )
      hasOutdatedNotice = true
    }
  } else {
    fs.writeFileSync(target.path, next)
    console.log(
      `Updated ${path.basename(target.path)} (${rows.length} package entries)`,
    )
  }
}

if (process.argv.includes('--check')) {
  if (hasOutdatedNotice) {
    process.exit(1)
  }
  console.log(
    `npm notice inventories are current (${rows.length} package entries each)`,
  )
}
