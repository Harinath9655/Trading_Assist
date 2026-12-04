export const connectMarketSocket = (callback)=>{


    const socket = new WebSocket(
        "ws://127.0.0.1:8000/ws/market"
    );


    socket.onopen = ()=>{

        console.log(
            "Market socket connected"
        );

    };


    socket.onmessage = (event)=>{


        const data = JSON.parse(
            event.data
        );


        callback(data);


    };


    socket.onerror = (error)=>{

        console.log(
            "Socket error",
            error
        );

    };


    socket.onclose = ()=>{

        console.log(
            "Market socket closed"
        );

    };


    return socket;

};