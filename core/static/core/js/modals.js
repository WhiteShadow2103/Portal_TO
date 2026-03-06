// Open/close modal and AJAX submit helper
console.log('modals.js loaded');
document.addEventListener('click', function (e) {
  const openBtn = e.target.closest('[data-modal-open]');
  const closeBtn = e.target.closest('[data-modal-close]');
  if (openBtn) {
    const selector = openBtn.getAttribute('data-modal-open');
    console.log('modal open requested for', selector);
    const modal = document.querySelector(selector);
    if (modal) {
      modal.style.display = 'flex';
      modal.classList.add('open');
      // focus first input if any
      const firstInput = modal.querySelector('input,select,textarea,button');
      if (firstInput) firstInput.focus();
    } else {
      console.warn('Modal element not found for selector', selector);
    }
  }
  if (closeBtn) {
    const modal = closeBtn.closest('.modal-backdrop');
    if (modal) {
      modal.style.display = 'none';
      modal.classList.remove('open');
    }
  }
});

function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}
const csrftoken = getCookie('csrftoken');

// helper to attach delete handler to a button
function attachDeleteHandler(btn) {
  if (!btn) return;
  btn.addEventListener('click', function () {
    const url = this.dataset.url;
    const nombre = this.dataset.nombre || this.dataset.titulo || '';
    if (!confirm(`Eliminar "${nombre}"?`)) return;
    fetch(url, {
      method: 'POST',
      headers: {
        'X-CSRFToken': csrftoken,
        'X-Requested-With': 'XMLHttpRequest'
      }
    }).then(resp => {
      if (resp.ok) {
        const tr = this.closest('tr');
        if (tr) tr.parentNode.removeChild(tr);
      } else {
        alert('No se pudo eliminar.');
      }
    }).catch(() => alert('Error de red'));
  });
}

function ajaxFormSubmit(form) {
  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    const url = form.action;
    const data = new FormData(form);
    fetch(url, {
      method: 'POST',
      body: data,
      headers: {
        'X-Requested-With': 'XMLHttpRequest',
        'X-CSRFToken': csrftoken,
      },
    })
      .then((resp) => {
        if (resp.ok) return resp.json().catch(() => ({}));
        throw new Error('Network response was not ok');
      })
      .then((data) => {
        // If backend returned created item data, update UI without reload
        if (data && data.created && data.item) {
          // close modal
          const modal = form.closest('.modal-backdrop');
          if (modal) {
            modal.style.display = 'none';
            modal.classList.remove('open');
          }

          // handle asignatura
          if (form.id === 'asignatura-form') {
            const item = data.item;
            const tabla = document.getElementById('tabla-asignaturas');
            if (tabla) {
              const tbody = tabla.querySelector('tbody') || tabla;
              const rowHtml = `\n<tr>\n<td>${item.nombre}</td>\n<td>${item.semestre}</td>\n<td>${item.docente}</td>\n<td><button type="button" class="btn btn-danger delete-btn" data-url="/asignaturas/${item.id}/eliminar/" data-nombre="${item.nombre}">Eliminar</button></td>\n</tr>`;
              tbody.insertAdjacentHTML('afterbegin', rowHtml);
              // attach handler to new delete button
              const newBtn = tbody.querySelector('tr:first-child .delete-btn');
              if (newBtn) attachDeleteHandler(newBtn);
            }
          }

          // handle recurso
          if (form.id === 'recurso-form') {
            const item = data.item;
            const tabla = document.getElementById('tabla-recursos');
            if (tabla) {
              const tbody = tabla.querySelector('tbody') || tabla;
              const archivoCell = item.archivo_url ? `<a href="${item.archivo_url}" target="_blank">Ver</a>` : '-';
              const rowHtml = `\n<tr>\n<td>${item.titulo}</td>\n<td>${item.asignatura}</td>\n<td>${item.tipo}</td>\n<td>${archivoCell}</td>\n<td><button type="button" class="btn btn-danger delete-btn" data-url="/recursos/${item.id}/eliminar/" data-titulo="${item.titulo}">Eliminar</button></td>\n</tr>`;
              tbody.insertAdjacentHTML('afterbegin', rowHtml);
              const newBtn = tbody.querySelector('tr:first-child .delete-btn');
              if (newBtn) attachDeleteHandler(newBtn);
            }
          }

          // brief success feedback
          try { alert('Guardado correctamente'); } catch (e) {}
          return;
        }

        // otherwise, fallback to reload
        window.location.reload();
      })
      .catch(() => alert('Error al guardar.'));
  });
}

document.addEventListener('DOMContentLoaded', function () {
  const recursoForm = document.getElementById('recurso-form');
  if (recursoForm) ajaxFormSubmit(recursoForm);
  const asignaturaForm = document.getElementById('asignatura-form');
  if (asignaturaForm) ajaxFormSubmit(asignaturaForm);
  
  // Instant search for recursos table
  const inputBusqueda = document.getElementById('input-busqueda');
  const tabla = document.getElementById('tabla-recursos');
  if (inputBusqueda && tabla) {
    const filas = tabla.getElementsByTagName('tr');
    inputBusqueda.addEventListener('keyup', function () {
      const filtro = this.value.toLowerCase();
      for (let i = 1; i < filas.length; i++) {
        const celdas = filas[i].getElementsByTagName('td');
        if (celdas.length > 0) {
          const texto = (celdas[0].innerText + ' ' + celdas[1].innerText).toLowerCase();
          filas[i].style.display = texto.indexOf(filtro) > -1 ? '' : 'none';
        }
      }
    });
  }

  // Attach handlers to existing delete buttons
  document.querySelectorAll('.delete-btn').forEach(btn => attachDeleteHandler(btn));
});
