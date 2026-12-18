import assert from 'node:assert/strict'
import { mkdtemp, rm, writeFile } from 'node:fs/promises'
import path from 'node:path'
import { pathToFileURL } from 'node:url'
import { createServer } from 'vite'

const { chromium } = await import(process.env.AURORA_PLAYWRIGHT_ENTRY
  ? pathToFileURL(process.env.AURORA_PLAYWRIGHT_ENTRY).href : 'playwright')
const host = 'aurora-audio.example.test'
const fixture = await mkdtemp(path.join(process.cwd(), '.aurora-audio-'))
const entry = '/' + path.basename(fixture) + '/entry.jsx'

function makeWave() {
  const rate = 8000
  const samples = rate * 3
  const data = Buffer.alloc(44 + samples * 2)
  data.write('RIFF', 0)
  data.writeUInt32LE(data.length - 8, 4)
  data.write('WAVEfmt ', 8)
  data.writeUInt32LE(16, 16)
  data.writeUInt16LE(1, 20)
  data.writeUInt16LE(1, 22)
  data.writeUInt32LE(rate, 24)
  data.writeUInt32LE(rate * 2, 28)
  data.writeUInt16LE(2, 32)
  data.writeUInt16LE(16, 34)
  data.write('data', 36)
  data.writeUInt32LE(samples * 2, 40)
  for (let index = 0; index < samples; index++) {
    data.writeInt16LE(Math.round(3000 * Math.sin(2 * Math.PI * 440 * index / rate)), 44 + index * 2)
  }
  return data
}

let server
let browser
try {
  await writeFile(path.join(fixture, 'entry.jsx'), `
    import React, { useState } from 'react'
    import { createRoot } from 'react-dom/client'
    import { AuroraStorySound } from '../src/components/Wrapped.jsx'
    import { useStore } from '../src/store/useStore.js'

    useStore.setState({ user: { id: 'browser-fixture' } })
    function Fixture() {
      const [open, setOpen] = useState(null)
      return <>
        <button onClick={() => setOpen('2026-12')}>Dezembro</button>
        <button onClick={() => setOpen('2026-11')}>Novembro</button>
        <button onClick={() => setOpen('annual')}>Ano</button>
        <button onClick={() => setOpen('2026-10')}>Sem faixa</button>
        <button onClick={() => setOpen(null)}>Fechar resumo</button>
        {open && <AuroraStorySound key={open} month={open === 'annual' ? null : open} year={2026} />}
      </>
    }
    createRoot(document.getElementById('root')).render(<Fixture />)
  `)
  server = await createServer({ server: { host: '127.0.0.1', port: 0, hmr: false }, logLevel: 'error' })
  await server.listen()
  const upstream = 'http://127.0.0.1:' + server.httpServer.address().port
  browser = await chromium.launch({
    executablePath: process.env.AURORA_BROWSER_EXECUTABLE || undefined,
    args: ['--mute-audio'],
  })

  const page = await browser.newPage({ serviceWorkers: 'block' })
  page.setDefaultTimeout(10000)
  const wave = makeWave()
  const requested = new Set()
  await page.route('**/*', async route => {
    const url = new URL(route.request().url())
    if (url.hostname !== host) return route.abort()
    if (url.pathname === '/auth/insights/trilha') {
      requested.add(url.search)
      if (url.searchParams.get('month') === '10') return route.fulfill({ status: 404, body: 'Sem faixa' })
      const range = /^bytes=(\d+)-(\d*)$/.exec(route.request().headers().range || '')
      if (!range) return route.fulfill({ contentType: 'audio/wav', body: wave })
      const start = Number(range[1])
      const end = Math.min(range[2] ? Number(range[2]) : wave.length - 1, wave.length - 1)
      if (start > end) return route.fulfill({ status: 416, headers: { 'Content-Range': 'bytes */' + wave.length } })
      return route.fulfill({
        status: 206,
        contentType: 'audio/wav',
        headers: { 'Content-Range': 'bytes ' + start + '-' + end + '/' + wave.length, 'Accept-Ranges': 'bytes' },
        body: wave.subarray(start, end + 1),
      })
    }
    if (url.pathname === '/') return route.fulfill({
      contentType: 'text/html',
      body: '<div id="root"></div><script type="module" src="/@vite/client"></script><script type="module" src="' + entry + '"></script>',
    })
    const response = await fetch(upstream + url.pathname + url.search)
    return route.fulfill({
      status: response.status,
      contentType: response.headers.get('content-type') || 'application/octet-stream',
      body: Buffer.from(await response.arrayBuffer()),
    })
  })

  await page.goto('https://' + host + ':8081/')
  const button = name => page.getByRole('button', { name, exact: true })
  for (const [label, query] of [
    ['Dezembro', '?periodo=mes&year=2026&month=12'],
    ['Novembro', '?periodo=mes&year=2026&month=11'],
    ['Ano', '?periodo=ano&year=2026'],
  ]) {
    await page.evaluate(() => localStorage.removeItem('aurora.insights.sound.browser-fixture'))
    await button(label).click()
    await button('Escutar trilha').click()
    await page.waitForFunction(() => {
      const audio = document.querySelector('audio')
      return audio && !audio.paused && audio.currentTime > 0.05
    })
    assert(requested.has(query), 'O navegador pediu a faixa do período ' + label)
    await button('Silenciar trilha').click()
    assert.equal(await page.locator('audio').evaluate(node => node.paused), true)
    await button('Escutar trilha').click()
    await button('Silenciar trilha').waitFor()
    const audio = await page.locator('audio').elementHandle()
    await button('Fechar resumo').click()
    await page.locator('audio').waitFor({ state: 'detached' })
    assert.equal(await audio.evaluate(node => node.paused), true)
    await audio.dispose()
  }
  await page.evaluate(() => localStorage.removeItem('aurora.insights.sound.browser-fixture'))
  await button('Sem faixa').click()
  await button('Escutar trilha').click()
  await button('Trilha indisponível').waitFor()
  assert.equal(await button('Trilha indisponível').isDisabled(), true)
  assert(requested.has('?periodo=mes&year=2026&month=10'))
  console.log('Chromium reproduziu o WAV de dezembro, novembro e ano, silenciou, parou ao fechar e tratou faixa ausente.')
} finally {
  try { await browser?.close() } finally {
    try { await server?.close() } finally { await rm(fixture, { recursive: true, force: true }) }
  }
}
