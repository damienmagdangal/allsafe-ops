import test from "node:test";
import assert from "node:assert/strict";
import {quote} from "../allsafe_ops/static/proposal.js";

const brief = {hours:[6,8], client:"Demo",title:"Review",goal:"Restore",constraint:"Keep data",handover:"Verify."};
test("Quote checks bounds and rounds the ceiling before calendar time",()=>{
  const draft=quote(brief,"PHP",350,8,25,5);
  assert.match(draft,/10 hours/);
  assert.match(draft,/3,500.00/);
  assert.match(draft,/2 weeks/);
  assert.match(draft,/5 days/);
  assert.match(quote(brief,"USD",20,8,1,0),/9 hours/);
  for(const v of [NaN,Infinity,100001,0,-1,1.5]) assert.equal(quote(brief,"PHP",v,8,25,5),null);
  assert.equal(quote(brief,"EUR",350,8,25,5),null);
  assert.equal(quote(brief,"PHP",350,0,25,5),null);
});
