const data = [

  {
    title:"NIFTY 50",
    value:"25,140",
    change:"+0.65%",
    color:"text-green-400"
  },

  {
    title:"SENSEX",
    value:"82,350",
    change:"+0.84%",
    color:"text-green-400"
  },

  {
    title:"BANKNIFTY",
    value:"56,420",
    change:"-0.20%",
    color:"text-red-400"
  }

];

const MarketOverview = () => {

  return (

    <div className="grid grid-cols-3 gap-5">

      {

        data.map((item,index)=>(

          <div
            key={index}
            className="bg-slate-800 rounded-xl p-6 shadow-lg"
          >

            <h3 className="text-gray-400">

              {item.title}

            </h3>

            <h1 className="text-3xl font-bold mt-3">

              {item.value}

            </h1>

            <p className={`${item.color} mt-3`}>

              {item.change}

            </p>

          </div>

        ))

      }

    </div>

  );

}

export default MarketOverview;