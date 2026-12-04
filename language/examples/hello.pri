# hello.pri — your first PRIMORA program
show "Hello, world!"

ask "What is your name?" and save as name
show "Welcome, " + name

set age to 20
if age is at least 18
    show "You can explore the next lesson."
else
    show "Keep learning and practising."
end

repeat 3 times
    show "PRIMORA makes programming readable."
end
