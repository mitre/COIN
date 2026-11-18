const menu = document.getElementById("documentation-menu");
if (menu) {
  const mobile = window.matchMedia("(width <= 50rem)");
  const adapt = () => { menu.open = !mobile.matches; };
  adapt();
  mobile.addEventListener("change", adapt);
}
