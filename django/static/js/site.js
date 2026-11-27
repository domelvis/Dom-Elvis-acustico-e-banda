document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.getElementById("menu-toggle");
  const menu = document.getElementById("main-menu");
  toggle?.addEventListener("click", () => {
    const isOpen = !menu.classList.contains("hidden");
    menu.classList.toggle("hidden", isOpen);
    menu.classList.toggle("flex", !isOpen);
    toggle.setAttribute("aria-expanded", String(!isOpen));
  });
  menu?.querySelectorAll("a").forEach(link => link.addEventListener("click", () => {
    if (window.innerWidth < 768) {
      menu.classList.add("hidden");
      menu.classList.remove("flex");
      toggle?.setAttribute("aria-expanded", "false");
    }
  }));
  const tabs = [...document.querySelectorAll(".genre-tab")];
  const songs = [...document.querySelectorAll("[data-song-genre]")];
  function activate(slug) {
    tabs.forEach(tab => {
      const active = tab.dataset.genre === slug;
      tab.classList.toggle("active", active);
      tab.setAttribute("aria-selected", String(active));
    });
    songs.forEach(song => song.hidden = song.dataset.songGenre !== slug);
  }
  tabs.forEach(tab => tab.addEventListener("click", () => activate(tab.dataset.genre)));
  if (tabs.length) activate(tabs[0].dataset.genre);
});
