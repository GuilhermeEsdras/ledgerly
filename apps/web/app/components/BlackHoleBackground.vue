<script setup lang="ts">
/**
 * Animated "black hole" behind the whole app: a Unicorn Studio WebGL scene, fixed during scroll.
 *
 * The runtime (a pinned version, never "latest") downloads only when motion is allowed, the data
 * saver is off and WebGL works. Until the scene draws its first frame, and after any failure
 * (network, 10 s deadline, lost WebGL context), the static CSS sky in assets/main.css is what
 * people see. data-us-dpi caps the pixel density at 1.5 to spare the GPU on retina screens.
 * Same scene and rules as the Lab's React version, so both sites look alike.
 */
declare global {
  interface Window {
    UnicornStudio?: { init: () => unknown; destroy?: () => void }
  }
}

const SCRIPT_ID = 'unicorn-studio-script'
const SCRIPT_SRC =
  'https://cdn.jsdelivr.net/gh/hiunicornstudio/unicornstudio.js@v1.4.29/dist/unicornStudio.umd.js'
const SCENE_ID = 'ILgOO23w4wEyPQOKyLO4'
const LOAD_DEADLINE_MS = 10_000

const enabled = ref(false)
const ready = ref(false)
const scene = ref<HTMLElement | null>(null)
let cleanup: (() => void) | undefined

function webglAvailable(): boolean {
  try {
    const canvas = document.createElement('canvas')
    return Boolean(canvas.getContext('webgl2') ?? canvas.getContext('webgl'))
  } catch {
    return false
  }
}

function heavyBackgroundAllowed(): boolean {
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  const saveData = (navigator as Navigator & { connection?: { saveData?: boolean } }).connection
    ?.saveData
  return !reduced && !saveData && webglAvailable()
}

function start(): void {
  let active = true
  const fail = () => {
    if (!active) return
    active = false
    ready.value = false
    enabled.value = false
    teardown()
  }
  const deadline = window.setTimeout(fail, LOAD_DEADLINE_MS)

  const initialize = () => {
    if (!active || !window.UnicornStudio) return
    Promise.resolve(window.UnicornStudio.init()).then(() => {
      if (!active || !scene.value?.querySelector('canvas')) return
      window.clearTimeout(deadline)
      ready.value = true
    }, fail)
  }

  const host = scene.value
  host?.addEventListener('webglcontextlost', fail, true)
  const existing = document.getElementById(SCRIPT_ID) as HTMLScriptElement | null
  const script = existing ?? document.createElement('script')
  if (!existing) {
    script.id = SCRIPT_ID
    script.src = SCRIPT_SRC
    script.async = true
    script.crossOrigin = 'anonymous'
  }
  script.addEventListener('load', initialize)
  script.addEventListener('error', fail)
  if (!existing) document.body.append(script)
  else initialize()

  function teardown() {
    window.clearTimeout(deadline)
    host?.removeEventListener('webglcontextlost', fail, true)
    script.removeEventListener('load', initialize)
    script.removeEventListener('error', fail)
    try {
      window.UnicornStudio?.destroy?.()
    } catch {
      // The runtime may have disposed of the scene already.
    }
  }

  cleanup = () => {
    active = false
    teardown()
  }
}

onMounted(async () => {
  if (!heavyBackgroundAllowed()) return
  enabled.value = true
  await nextTick()
  start()
})

onBeforeUnmount(() => cleanup?.())
</script>

<template>
  <div v-if="enabled" class="black-hole" :class="{ ready }" aria-hidden="true">
    <div class="aura">
      <div ref="scene" class="scene" :data-us-project="SCENE_ID" data-us-dpi="1.5" />
    </div>
  </div>
</template>

<style scoped>
/* Above the static sky (body::before, z-index -1), below every piece of content. */
.black-hole {
  position: fixed;
  inset: 0;
  z-index: -1;
  overflow: hidden;
  pointer-events: none;
  opacity: 0;
  transition: opacity var(--duration-reveal) var(--ease-out);
}

.black-hole.ready {
  opacity: 1;
}

/* The scene fades out towards the bottom so it melts into the page background. */
.aura {
  position: absolute;
  inset: 0 0 auto;
  height: 120vh;
  mix-blend-mode: screen;
  mask-image: linear-gradient(to bottom, #000 0%, #000 70%, transparent);
}

.scene {
  position: absolute;
  inset: 0;
}
</style>
