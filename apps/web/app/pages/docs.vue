<script setup lang="ts">
import { repoLink, useDocsContent } from '~/features/docs/useDocsContent'

const { content, folder } = useDocsContent()

useHead(() => ({ title: `${content.value.title} · Ledgerly` }))

const sections = computed(() => {
  const toc = content.value.toc
  return [
    { id: 'architecture', label: toc.architecture },
    { id: 'flow', label: toc.flow },
    { id: 'principles', label: toc.principles },
    { id: 'solid', label: toc.solid },
    { id: 'stack', label: toc.stack },
    { id: 'scale', label: toc.scale },
  ]
})
</script>

<template>
  <main id="main" class="page">
    <header class="intro rise">
      <p class="eyebrow">Ledgerly · Engineering</p>
      <h1>{{ content.title }}</h1>
      <p class="lead">{{ content.lead }}</p>
      <a :href="repoLink(folder)" class="btn btn-sm repo" target="_blank" rel="noopener">
        {{ content.repoLabel }} ↗
      </a>
    </header>

    <div class="layout">
      <nav class="toc" :aria-label="content.tocLabel">
        <p class="eyebrow">{{ content.tocLabel }}</p>
        <ol>
          <li v-for="section in sections" :key="section.id">
            <a :href="`#${section.id}`">{{ section.label }}</a>
          </li>
        </ol>
      </nav>

      <div class="body">
        <section id="architecture" class="section" aria-labelledby="architecture-title">
          <h2 id="architecture-title">{{ content.architecture.title }}</h2>
          <p class="muted">{{ content.architecture.lead }}</p>
          <!-- Concentric rings: the domain in the middle, the delivery mechanism outside. -->
          <DocsRings :layers="content.architecture.layers" />
          <ol class="layers">
            <li v-for="(layer, index) in content.architecture.layers" :key="layer.path" class="card layer">
              <span class="ring-index" :data-ring="index">{{ index + 1 }}</span>
              <div>
                <h3>{{ layer.name }}</h3>
                <a :href="repoLink(layer.path)" class="path mono" target="_blank" rel="noopener">{{ layer.path }}</a>
                <p class="muted">{{ layer.role }}</p>
              </div>
            </li>
          </ol>
          <p class="callout">{{ content.architecture.rule }}</p>
        </section>

        <section id="flow" class="section" aria-labelledby="flow-title">
          <h2 id="flow-title">{{ content.flow.title }}</h2>
          <p class="muted">{{ content.flow.lead }}</p>
          <ol class="steps">
            <li v-for="step in content.flow.steps" :key="step.path" class="step">
              <h3>{{ step.title }}</h3>
              <p class="muted">{{ step.text }}</p>
              <a :href="repoLink(step.path)" class="path mono" target="_blank" rel="noopener">{{ step.path }}</a>
            </li>
          </ol>
        </section>

        <section id="principles" class="section" aria-labelledby="principles-title">
          <h2 id="principles-title">{{ content.principles.title }}</h2>
          <p class="muted">{{ content.principles.lead }}</p>
          <div class="grid">
            <article v-for="item in content.principles.items" :key="item.name" class="card item">
              <h3>{{ item.name }}</h3>
              <p class="muted">{{ item.plain }}</p>
              <ul class="refs">
                <li v-for="ref in item.where" :key="ref.path">
                  <a :href="repoLink(ref.path)" class="path mono" target="_blank" rel="noopener">{{ ref.path }}</a>
                  <span class="hint">{{ ref.note }}</span>
                </li>
              </ul>
            </article>
          </div>
        </section>

        <section id="solid" class="section" aria-labelledby="solid-title">
          <h2 id="solid-title">{{ content.solid.title }}</h2>
          <p class="muted">{{ content.solid.lead }}</p>
          <ul class="solid">
            <li v-for="item in content.solid.items" :key="item.letter" class="card solid-item">
              <span class="letter gradient-text" aria-hidden="true">{{ item.letter }}</span>
              <div>
                <h3>{{ item.name }}</h3>
                <p class="muted">{{ item.plain }}</p>
                <a :href="repoLink(item.where.path)" class="path mono" target="_blank" rel="noopener">{{ item.where.path }}</a>
                <span class="hint"> · {{ item.where.note }}</span>
              </div>
            </li>
          </ul>
        </section>

        <section id="stack" class="section" aria-labelledby="stack-title">
          <h2 id="stack-title">{{ content.stack.title }}</h2>
          <p class="muted">{{ content.stack.lead }}</p>
          <div class="stack">
            <article v-for="item in content.stack.items" :key="item.name" class="card tech">
              <h3>{{ item.name }}</h3>
              <pre class="snippet"><code>{{ item.snippet }}</code></pre>
              <dl>
                <div>
                  <dt>{{ content.stack.labels.why }}</dt>
                  <dd>{{ item.why }}</dd>
                </div>
                <div>
                  <dt>{{ content.stack.labels.where }}</dt>
                  <dd><a :href="repoLink(item.where)" class="path mono" target="_blank" rel="noopener">{{ item.where }}</a></dd>
                </div>
                <div>
                  <dt>{{ content.stack.labels.solves }}</dt>
                  <dd>{{ item.solves }}</dd>
                </div>
                <div>
                  <dt>{{ content.stack.labels.usedBy }}</dt>
                  <dd>{{ item.usedBy }}</dd>
                </div>
                <div>
                  <dt>{{ content.stack.labels.scale }}</dt>
                  <dd>{{ item.scale }}</dd>
                </div>
              </dl>
            </article>
          </div>
        </section>

        <section id="scale" class="section" aria-labelledby="scale-title">
          <h2 id="scale-title">{{ content.scale.title }}</h2>
          <p class="muted">{{ content.scale.lead }}</p>
          <ol class="scale">
            <li v-for="item in content.scale.items" :key="item.name" class="card item">
              <h3>{{ item.name }}</h3>
              <p class="muted">{{ item.text }}</p>
            </li>
          </ol>
          <p class="hint note">{{ content.scale.note }}</p>
        </section>
      </div>
    </div>
  </main>
</template>

<style scoped>
.page {
  width: 100%;
  max-width: 1180px;
  margin: 0 auto;
  padding: 24px 24px 0;
}

.intro {
  max-width: 760px;
  padding: clamp(24px, 5vw, 48px) 0 clamp(24px, 4vw, 40px);
}

h1 {
  margin: 12px 0 16px;
  font-size: var(--text-display);
  letter-spacing: -0.04em;
  line-height: 1.04;
}

.lead {
  color: var(--muted);
  font-size: var(--text-lg);
}

.repo {
  margin-top: 20px;
}

.layout {
  display: grid;
  grid-template-columns: 200px minmax(0, 1fr);
  gap: 48px;
  align-items: start;
}

.toc {
  position: sticky;
  top: 24px;
}

.toc ol {
  display: grid;
  gap: 2px;
  margin: 10px 0 0;
  padding: 0;
  list-style: none;
}

.toc a {
  display: block;
  padding: 6px 10px;
  border-radius: 10px;
  color: var(--muted);
  font-size: var(--text-sm);
  text-decoration: none;
  transition:
    color var(--duration-ui),
    background var(--duration-ui);
}

.toc a:hover {
  background: var(--surface-strong);
  color: var(--text);
}

.body {
  display: grid;
  gap: clamp(48px, 7vw, 88px);
}

.section {
  display: grid;
  gap: 14px;
  scroll-margin-top: 24px;
}

.section h2 {
  font-size: var(--text-2xl);
}

h3 {
  font-size: var(--text-lg);
}

.path {
  color: var(--violet-soft);
  text-decoration: none;
  word-break: break-all;
}

.path:hover {
  text-decoration: underline;
}

.layers {
  display: grid;
  gap: 10px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.layer {
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 16px;
  padding: 18px;
}

.layer p {
  margin-top: 6px;
  font-size: var(--text-sm);
}

.ring-index {
  display: grid;
  place-items: center;
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background: rgba(139, 92, 246, 0.2);
  font: 700 var(--text-sm) var(--mono);
}

.callout {
  padding: 16px 18px;
  border-left: 3px solid var(--violet);
  border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
  background: rgba(139, 92, 246, 0.08);
}

.steps {
  display: grid;
  gap: 0;
  margin: 0;
  padding: 0;
  counter-reset: step;
  list-style: none;
}

.step {
  position: relative;
  display: grid;
  gap: 4px;
  padding: 0 0 22px 44px;
  counter-increment: step;
}

.step::before {
  content: counter(step);
  position: absolute;
  top: 0;
  left: 0;
  display: grid;
  place-items: center;
  width: 28px;
  height: 28px;
  border: 1px solid var(--hairline-strong);
  border-radius: 50%;
  background: var(--bg);
  font: 600 var(--text-xs) var(--mono);
}

.step:not(:last-child)::after {
  content: '';
  position: absolute;
  top: 30px;
  bottom: 2px;
  left: 14px;
  width: 1px;
  background: var(--hairline-strong);
}

.step p {
  font-size: var(--text-sm);
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 300px), 1fr));
  gap: 12px;
}

.item {
  display: grid;
  align-content: start;
  gap: 8px;
  padding: 18px;
}

.item p {
  font-size: var(--text-sm);
}

.refs {
  display: grid;
  gap: 6px;
  margin: 4px 0 0;
  padding: 0;
  list-style: none;
  font-size: var(--text-xs);
}

.refs li {
  display: grid;
}

.solid {
  display: grid;
  gap: 10px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.solid-item {
  display: grid;
  grid-template-columns: 56px 1fr;
  gap: 16px;
  padding: 18px;
}

.solid-item p {
  margin: 4px 0 6px;
  font-size: var(--text-sm);
}

.letter {
  font-size: 44px;
  font-weight: 800;
  line-height: 1;
}

.stack {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 420px), 1fr));
  gap: 12px;
}

.tech {
  display: grid;
  align-content: start;
  gap: 12px;
  padding: 20px;
}

.snippet {
  margin: 0;
  padding: 12px 14px;
  overflow-x: auto;
  border-radius: var(--radius-sm);
  background: rgba(0, 0, 0, 0.4);
  color: #c4b5fd;
  font: 12px/1.6 var(--mono);
}

dl {
  display: grid;
  gap: 10px;
  margin: 0;
}

dt {
  color: var(--faint);
  font-size: var(--text-xs);
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

dd {
  margin: 2px 0 0;
  color: var(--muted);
  font-size: var(--text-sm);
}

.scale {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 280px), 1fr));
  gap: 12px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.note {
  margin-top: 4px;
}

@media (max-width: 900px) {
  .layout {
    grid-template-columns: 1fr;
    gap: 24px;
  }

  .toc {
    position: static;
  }

  .toc ol {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }

  .toc a {
    border: 1px solid var(--hairline);
    border-radius: 999px;
  }
}
</style>
