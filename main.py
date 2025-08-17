from services import amloService, azureService
import traceback 
import asyncio
import aiocron
from datetime import datetime

async def main() -> None:
    cron_midnight = aiocron.crontab('30 0 * * *', func=update_amlo_list, args=("At 12:30 AM",), start=True)

    # cron_every_minute = aiocron.crontab('*/8 * * * *', func=update_amlo_list, args=("Check every 8 minutes",), start=True)

    while True:
        await asyncio.sleep(1)

async def update_amlo_list(param):
    df = amloService.create_amlo_df()
    if df.shape[0] == 0:
        try:
            amloService.reset_data()
            amloService.append_data_from_multiple_urls()
            df = amloService.create_amlo_df()
        except Exception as err:
            error = err
            traceback.print_exc()
            exit()

    if df.shape[0] != 0:
        # now = datetime.now()
        # dt_string = now.strftime('%d%m%Y-%M')
        # filename = 'amlo-list-'+dt_string+'.csv'        
        # df.to_csv(filename, index=False, encoding='utf-8-sig', date_format='%Y-%m-%d')
        # df[df.batchDate.isin([20240306,20240212])].to_csv('test.csv', index=False, encoding='utf-8-sig', date_format='%Y-%m-%d')
        await azureService.upsert_amlo_list(df)

if __name__ == '__main__':
    asyncio.run(main())
