"""Meter calculations, client errors and retry scheduling using synthetic data."""
import unittest
import datetime as dt
from uuid import uuid4
from unittest.mock import patch
from types import SimpleNamespace
import requests
from test_auth import module

module("homeassistant.components")
module("homeassistant.components.sensor",
       SensorDeviceClass=SimpleNamespace(ENERGY="energy", MONETARY="monetary", TIMESTAMP="timestamp"),
       SensorEntity=type("Sensor", (), {}), SensorStateClass=SimpleNamespace(TOTAL="total"))
module("homeassistant.helpers.entity", DeviceInfo=dict)
module("homeassistant.helpers.entity_platform", AddEntitiesCallback=object)
module("homeassistant.helpers.update_coordinator", CoordinatorEntity=type("Entity", (), {}),
       DataUpdateCoordinator=object)
import homeassistant.const as const
const.EntityCategory=SimpleNamespace(DIAGNOSTIC="diagnostic")
const.UnitOfEnergy=SimpleNamespace(KILO_WATT_HOUR="kWh")
from china_southern_power_grid_stat import readings as r, sensor as s, csg_client as api

DATE=dt.date(2026,12,31)
STAMP="2026-12-31T16:11:40+08:00"
DAY="2026-12-30"

class DataTest(unittest.TestCase):
    def calc(self,answers,old=None):
        return r.build(DATE,STAMP,answers,old or {})[0]

    def test_real_zero_and_missing(self):
        result=self.calc({"balance":(0,0),"current_cost":(0,0,{},[{"date":DAY,"charge":0,"kwh":0}])})
        for k in ("balance","arrears","latest_day_cost","latest_day_kwh","this_month_total_cost"):
            self.assertEqual(0,result[k]["value"])
        self.assertNotIn("yesterday_kwh",self.calc({}))

    def test_missing_garbage_not_zero(self):
        for value in [None,True,"","NaN","inf","--",{},[]]:
            self.assertNotIn("balance",self.calc({"balance":(value,0)}))

    def test_readings_merge_by_date(self):
        rows=r.merge_rows([[{"date":DAY,"kwh":3},{"date":"2026-12-28","kwh":1}],
                           [{"date":"2026-12-28","charge":4},{"date":"2026-11-28","charge":1}]],"2026-12")
        self.assertEqual(rows,[{"date":"2026-12-28","kwh":1,"charge":4},{"date":DAY,"kwh":3}])

    def test_missing_yesterday_fallback(self):
        result=self.calc({"current_usage":(30,[{"date":DAY,"kwh":0}])})
        self.assertEqual(result["yesterday_kwh"]["value"],0)
        self.assertNotIn("latest_day_cost",result)
        self.assertNotIn("yesterday_kwh",self.calc({"current_usage":(30,[{"date":"2026-12-28","kwh":4}])}))

    def test_annual_bills_exact_period_only(self):
        data=self.calc({"year":(500,230,[{"month":"2026-11","charge":37,"kwh":91},
                       {"month":"2026-12","charge":0},{"month":"2025-11","charge":999}])})
        self.assertEqual(37,data["last_month_total_cost"]["value"])
        self.assertEqual("年度账单月明细",data["last_month_total_cost"]["source"])
        self.assertNotIn("this_month_total_cost",data)

    def test_second_poll_preserves_previous_day_series(self):
        bill = {"year":(500,230,[{"month":"2026-11","charge":37,"kwh":91}])}
        days = [{"date":f"2026-11-{i:02d}", "kwh":float(i)} for i in range(1,31)]
        first = self.calc({**bill,"previous_usage":(92,days)})
        second = self.calc(bill,first)
        for key in ("last_month_total_cost","last_month_total_usage"):
            self.assertEqual(first[key],second[key])
            self.assertEqual(days,second[key]["attrs"]["last_month_by_day"])
        self.assertEqual(second["last_month_total_usage"]["value"],92)

    def test_prior_december(self):
        values,_=r.build(dt.date(2027,1,1),"2027-01-01T01:00:00+08:00",
                          {"prior_year":(88,42,[{"month":"202612","charge":67}])},{})
        self.assertEqual(67,values["last_month_total_cost"]["value"])

    def test_rollover_drops_stale_summaries(self):
        sample=self.calc({"balance":(24,0),"year":(30,60,[]),"yesterday":12,
                          "current_cost":(3,5,{"ladder":1},[]),"previous_cost":(11,14,{},[])})
        kept=r.applicable(sample,dt.date(2027,1,1))
        self.assertEqual(set(kept),{"balance","arrears"})

    def test_newer_day_cannot_inherit_old_cost(self):
        old=self.calc({"current_cost":(31,80,{},[{"date":"2026-12-29","kwh":5,"charge":3}])})
        values=self.calc({"current_usage":(92,[{"date":DAY,"kwh":8}])},old)
        self.assertNotIn("latest_day_cost",values)
        self.assertEqual(values['latest_day_kwh']['value'],8)
        self.assertEqual(values['this_month_total_cost']['time'],STAMP)

    def test_backoff(self):
        t=dt.datetime(2026,12,30,5,tzinfo=s.CN)
        self.assertEqual([s.next_interval(t,14400,i) for i in range(7)],[14400,60,300,900,1800,3600,3600])
        self.assertEqual(s.next_interval(t,14400,1,True),3600)
        self.assertLessEqual(s.next_interval(t.replace(hour=23,minute=59),14400,0),81)

    def test_no_payload_in_exceptions(self):
        self.assertNotIn("TEST_SECRET",str(api.CSGAPIError("02","TEST_SECRET")))
        self.assertEqual(s.failure_reason(requests.ConnectionError("Failed to resolve TEST_SECRET")),"DNS 解析失败")

    def test_client_limits(self):
        c=api.CSGClient(uuid4().hex)
        reply=SimpleNamespace(status_code=200,content=b'{"sta":"00"}',headers={})
        with patch.object(c._session,"post",return_value=reply) as post:
            c._make_request("test",{})
            self.assertEqual(post.call_args.kwargs["timeout"],(5,12))
            self.assertFalse(post.call_args.kwargs["allow_redirects"])
        c.close()

    def test_bad_cache(self):
        self.assertEqual({},r.applicable({"balance":{"period":"meter","value":1,"time":"invalid","attrs":{}}},DATE))
        self.assertEqual({},r.applicable("bad",DATE))

    def test_no_false_relogin(self):
        self.assertFalse(s.is_transient(api.CSGAPIError("02","failure")))
        self.assertFalse(s.is_transient(api.NotLoggedIn("04","expired")))
        self.assertTrue(s.is_transient(api.CSGHTTPError(503)))
        self.assertFalse(s.is_transient(api.CSGHTTPError(429)))
        self.assertTrue(s.is_transient(requests.ConnectionError()))

if __name__=="__main__":
    unittest.main()
