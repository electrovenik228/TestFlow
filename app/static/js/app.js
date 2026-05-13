document.addEventListener('DOMContentLoaded', () => {
  const progressFill = document.querySelector('.progress-bar-fill');
  if (progressFill) {
    const width = progressFill.style.width;
    progressFill.style.width = '0%';
    requestAnimationFrame(() => {
      setTimeout(() => { progressFill.style.width = width; }, 50);
    });
  }
});
