const API = "http://<YOUR_BACKEND_HOST>:8000";
let token = ""; // set admin token after login

async function loadTickets(){
  const res = await fetch(API + "/tickets");
  const tickets = await res.json();
  const tbody = document.querySelector("#tickets tbody");
  tbody.innerHTML = "";
  tickets.forEach(t=>{
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${t.ticket_no}</td><td>${t.price}</td><td>${t.status}</td><td>${t.prize_rank || ''}</td>
    <td><button onclick="setSold('${t.ticket_no}')">Mark Sold</button></td>`;
    tbody.appendChild(tr);
  });
}

async function setSold(ticket_no){
  const res = await fetch(API + "/admin/set-sold", {
    method:"POST",
    headers: {'Content-Type':'application/json','Authorization': 'Bearer '+token},
    body: JSON.stringify({ticket_no})
  });
  if(res.ok) alert("Marked sold");
  loadTickets();
}

async function downloadMaster(){
  window.location = API + "/admin/master-download";
}

loadTickets();
 
