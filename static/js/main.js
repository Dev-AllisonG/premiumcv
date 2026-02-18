function addExp() {
    const div = document.createElement('div');
    div.className = 'exp-box mt-3';
    div.innerHTML = `
        <button type="button" class="btn-remove" onclick="this.parentElement.remove()">✕</button>
        <input type="text" name="empresa[]" class="form-control mb-2 fw-bold" placeholder="Empresa">
        <div class="row g-2 mb-2">
            <div class="col-6"><input type="text" name="cargo[]" class="form-control" placeholder="Cargo"></div>
            <div class="col-6"><input type="text" name="periodo[]" class="form-control" placeholder="Período"></div>
        </div>
        <textarea name="atividades[]" class="form-control" rows="3"></textarea>`;
    document.getElementById('exp-container').appendChild(div);
}

document.addEventListener('DOMContentLoaded', () => {
    const colorPicker = document.getElementById('colorPicker');
    if (colorPicker) {
        colorPicker.addEventListener('input', (e) => {
            document.documentElement.style.setProperty('--main-color', e.target.value);
        });
    }
});
