(() => {
  const heading = document.getElementById("changelist-filter-header")
  if (heading) {
    const mobile = matchMedia("(max-width:767px)")
    const title = heading.textContent
    const button = document.createElement("button")
    button.type = "button"
    button.className = "kt-filter-toggle"
    button.textContent = title
    button.setAttribute("aria-expanded", "false")
    button.onclick = () => button.setAttribute("aria-expanded", String(button.getAttribute("aria-expanded") !== "true"))
    const update = () => heading.replaceChildren(mobile.matches ? button : title)
    mobile.addEventListener("change", update)
    update()
  }
  const normalize = text => text.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "").replace(/đ/g, "d")
  const search = document.getElementById("kt-filter") || document.getElementById("nav-filter")
  if (search) {
    const sections = Array.from(document.querySelectorAll(".kt-section"))
    search.placeholder = "Tìm chức năng…"
    function filter() {
      const value = normalize(search.value.trim())
      let count = 0
      for (const section of sections) {
        const title = section.querySelector("caption").textContent
        let visible = false
        for (const row of section.querySelectorAll("tbody tr")) {
          const match = normalize(title + " " + row.querySelector("th").textContent).includes(value)
          row.style.display = match ? "" : "none"
          if (match) { count++; visible = true }
        }
        section.hidden = !visible
      }
      const empty = document.getElementById("kt-no-match")
      if (empty) empty.hidden = count > 0 || !value
      search.classList.toggle("no-results", count === 0 && !!value)
    }
    for (const event of ["change","input","keyup"]) search.addEventListener(event, filter)
    search.addEventListener("keydown", event => {
      if (event.key === "Escape") { search.value = ""; filter() }
      if (event.key === "Enter") {
        const link = sections.flatMap(section => Array.from(section.querySelectorAll("th a"))).find(a => a.offsetWidth)
        if (link) { event.preventDefault(); link.click() }
      }
    })
    filter()
  }
  for (const link of document.querySelectorAll(".kt-jump a")) {
    link.addEventListener("click", () => {
      const details = document.getElementById(link.hash.slice(1))?.closest("details")
      if (details) details.open = true
    })
  }
})()
