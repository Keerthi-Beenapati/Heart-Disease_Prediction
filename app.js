const express = require('express')
const app = express()
const port = 3000

app.get('/',(req, res) => {
    res.send('Kittu')
})

app.listen(port, () =>{
    console.log('Example app listening or port ${port}')
})
