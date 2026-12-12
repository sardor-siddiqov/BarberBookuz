document.querySelectorAll('input[type="file"]').forEach((input) => {
  const picker = document.createElement('span');
  picker.className = 'file-picker';
  input.parentNode.insertBefore(picker, input);
  picker.appendChild(input);
  input.classList.add('file-picker-native');
  input.setAttribute('aria-hidden', 'true');
  input.setAttribute('tabindex', '-1');

  const button = document.createElement('button');
  button.type = 'button';
  button.id = `${input.id}-choose`;
  button.className = 'btn btn-gold file-picker-button';
  button.textContent = 'Fayl tanlash';
  button.disabled = input.disabled;
  button.setAttribute('aria-controls', input.id);

  const filename = document.createElement('span');
  filename.className = 'file-picker-name';
  filename.textContent = 'Fayl tanlanmagan';
  filename.setAttribute('aria-live', 'polite');

  const label = Array.from(document.querySelectorAll('label')).find(
    (candidate) => candidate.htmlFor === input.id,
  );
  if (label) {
    button.setAttribute('aria-label', `${label.textContent.trim()} fayl tanlash`);
    label.htmlFor = button.id;
  }

  button.addEventListener('click', () => input.click());
  input.addEventListener('change', () => {
    const selectedFiles = Array.from(input.files || []);
    filename.textContent = selectedFiles.length
      ? selectedFiles.map((file) => file.name).join(', ')
      : 'Fayl tanlanmagan';
  });

  picker.append(button, filename);
});
