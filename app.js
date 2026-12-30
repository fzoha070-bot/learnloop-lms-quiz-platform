const quiz=document.querySelector('#quiz')
if(quiz){
  function update(){
    const count=quiz.querySelectorAll(':checked').length
    const bar=quiz.querySelector('progress')
    bar.value=count
    document.querySelector('#count').textContent=count+' of '+bar.max+' answered'
  }
  quiz.onchange=update
  window.addEventListener('pageshow',update)
  quiz.onsubmit=()=>confirm('Submit your answers for grading?')
}
const search=document.querySelector('#search')
if(search)search.oninput=()=>{
  for(const card of document.querySelectorAll('.entry'))
    card.hidden=!card.textContent.toLowerCase().includes(search.value.trim().toLowerCase())
}
const publish=document.querySelector('#publish')
if(publish)publish.onsubmit=()=>confirm('Publish and lock this course?')
