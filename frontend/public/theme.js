// Apply the saved palette before the first paint, including profiles upgraded from v1.
try {
  const key='ktdoj:theme'
  const previous=localStorage.getItem('ktdoj:profile-theme')
  if(!localStorage.getItem(key)&&['light','dark'].includes(previous))localStorage.setItem(key,previous)
  const value=localStorage.getItem(key)
  const dark=value==='dark'||(value!=='light'&&matchMedia('(prefers-color-scheme: dark)').matches)
  document.documentElement.classList.toggle('dark',dark)
  document.documentElement.dataset.theme=dark?'dark':'light'
  document.documentElement.style.colorScheme=dark?'dark':'light'
} catch { /* Storage is optional. */ }
