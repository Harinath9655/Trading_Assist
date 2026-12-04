const stocks = [

"RELIANCE",

"TCS",

"INFY",

"HDFCBANK",

"ICICIBANK"

];

const Watchlist = ()=>{

    return(

        <div className="bg-slate-800 rounded-xl p-6">

            <h2 className="text-xl font-bold mb-5">

                Watchlist

            </h2>

            {

                stocks.map((stock,index)=>(

                    <div
                        key={index}
                        className="py-3 border-b border-slate-700"
                    >

                        {stock}

                    </div>

                ))

            }

        </div>

    )

}

export default Watchlist;