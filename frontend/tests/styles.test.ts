import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import test from 'node:test'

const styles = readFileSync(new URL('../src/styles.css', import.meta.url), 'utf8')

test('uses Microsoft YaHei as the primary UI font and a readable base size', () => {
  assert.match(styles, /--font:\s*"Microsoft YaHei",\s*"微软雅黑"/)
  assert.match(styles, /body\s*\{[^}]*font-size:\s*14px/s)
})

test('checkboxes have a compact fixed size instead of inheriting text input dimensions', () => {
  assert.match(styles, /input\[type="checkbox"\]\s*\{[^}]*width:\s*15px;[^}]*height:\s*15px;[^}]*min-height:\s*0/s)
})
