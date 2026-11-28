Ticket #13464 do Trac (enhancement, componente web frontend)

Resumo: Allow bcrypt authentication

.htpasswd file format used for Trac authentication allows for bcrypt password digest but the current Trac implementation doesn't reflect this (the user is not authenticated). I propose to add this functionality.
