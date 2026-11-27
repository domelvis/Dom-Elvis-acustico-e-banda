document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.getElementById("menu-toggle");
  const menu = document.getElementById("main-menu");

  function closeMenu() {
    menu?.classList.remove("is-open");
    toggle?.setAttribute("aria-expanded", "false");
    toggle?.setAttribute("aria-label", "Abrir menu");
  }

  toggle?.addEventListener("click", () => {
    const isOpen = menu.classList.toggle("is-open");
    toggle.setAttribute("aria-expanded", String(isOpen));
    toggle.setAttribute("aria-label", isOpen ? "Fechar menu" : "Abrir menu");
  });

  menu?.querySelectorAll("a").forEach(link => {
    link.addEventListener("click", closeMenu);
  });

  document.addEventListener("keydown", event => {
    if (event.key === "Escape") closeMenu();
  });

  const tabs = [...document.querySelectorAll(".genre-tab")];
  const songs = [...document.querySelectorAll("[data-song-genre]")];
  const search = document.getElementById("song-search");
  const emptyState = document.getElementById("song-empty");
  let activeGenre = "all";

  function normalize(value) {
    return value.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  }

  function filterSongs() {
    const term = normalize(search?.value.trim() || "");
    let visibleCount = 0;
    songs.forEach(song => {
      const matchesGenre = activeGenre === "all" || song.dataset.songGenre === activeGenre;
      const matchesSearch = normalize(song.dataset.songSearch || "").includes(term);
      const visible = matchesGenre && matchesSearch;
      song.hidden = !visible;
      if (visible) visibleCount += 1;
    });
    if (emptyState) emptyState.classList.toggle("hidden", visibleCount > 0);
  }

  tabs.forEach(tab => {
    tab.addEventListener("click", () => {
      activeGenre = tab.dataset.genre;
      tabs.forEach(item => {
        const active = item === tab;
        item.classList.toggle("active", active);
        item.setAttribute("aria-pressed", String(active));
      });
      filterSongs();
    });
  });

  search?.addEventListener("input", filterSongs);
  filterSongs();
});
