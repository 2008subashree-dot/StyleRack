document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".flash").forEach((item) => {
    window.setTimeout(() => item.classList.add("fade"), 4200);
  });
  document.querySelectorAll('input[type="number"]').forEach((input) => {
    input.addEventListener("change", () => {
      const min = Number(input.min || 0);
      const max = Number(input.max || 999);
      let value = Number(input.value || min);
      input.value = Math.max(min, Math.min(max, value));
    });
  });
});
