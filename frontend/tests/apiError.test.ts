import assert from 'node:assert/strict'
import test from 'node:test'

import { extractApiErrorMessage } from '../src/services/apiError.ts'

test('extracts the backend APIError nested message', () => {
  const payload = {
    detail: {
      error: {
        code: 'INVALID_CREDENTIALS',
        message: '用户名或密码错误',
        details: {}
      }
    }
  }

  assert.equal(extractApiErrorMessage(payload, '登录失败'), '用户名或密码错误')
})

test('never renders an object as the error message', () => {
  assert.equal(extractApiErrorMessage({ detail: { unexpected: true } }, '请求失败'), '请求失败')
})
