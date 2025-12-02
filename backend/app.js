import express from "express";
const app = express();
import dotenv from 'dotenv';
import { connectDatabase } from "./config/dbConnect.js";
import errorMiddleware from "./middlewares/errors.js"


//handle exceptions
process.on('uncaughtException', (err)=> {
    console.log(`ERROR: ${err}`);
    console.log('Shutting Down due to exception');
    process.exit(1);
    
    
})

dotenv.config({ path: "backend/config/config.env" });

//connecting to database
connectDatabase();

app.use(express.json());



// import all routes
import productRoutes from './routes/products.js'


app.use("/api/v1",productRoutes);
app.use(errorMiddleware);

const server = app.listen(process.env.PORT, () => {
    console.log(`Server started on port ${process.env.PORT} in ${process.env.NODE_ENV} mode.`);
});

//handle promise rejection
process.on('unhandledRejection', (err) => {
    console.log(`ERROR: ${err}`);
    console.log('Shutting down server due to Promise Rejection');
    server.close(() => {
        process.exit(1);
    });
});