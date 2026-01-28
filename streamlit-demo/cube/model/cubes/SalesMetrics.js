// model/SalesMetrics.js
cube(`SalesMetrics`, {
  sql: `
    SELECT
      o.o_orderkey as orderkey,
      o.o_custkey as cuskey,
      o.o_orderdate as orderdate,
      o.o_totalprice as totalprice,
      l.l_linenumber as linenumber,
      l.l_partkey as partkey,
      l.l_quantity as quantity,
      l.l_extendedprice as extendedprice,
      c.c_name as customer_name,
      c.c_nationkey as nationkey
    FROM orders o
    JOIN lineitem l ON o.o_orderkey = l.l_orderkey
    JOIN customer c ON o.o_custkey = c.c_custkey
  `,

  // Measures - 你可以直接做業務 KPI
  measures: {
    totalRevenue: {
      sql: `extendedprice`,
      type: `sum`
    },
    totalOrders: {
      sql: `orderkey`,
      type: `countDistinct`
    },
    totalQuantity: {
      sql: `quantity`,
      type: `sum`
    },
    avgOrderValue: {
      sql: `totalprice`,
      type: `avg`
    }
  },

  // Dimensions - 用來 slice/dice
  dimensions: {
    orderKey: {
      sql: `orderkey`,
      type: `number`,
      primaryKey: true
    },
    customerKey: {
    sql: `cuskey`,
    type: `number`
      },
    customerName: {
      sql: `customer_name`,
      type: `string`
    },
    nationKey: {
      sql: `nationkey`,
      type: `number`
    },
    orderDate: {
      sql: `orderdate`,
      type: `time`
    },
    partKey: {
      sql: `partkey`,
      type: `number`
    }
  },

  // Optional: Pre-aggregation example
//   preAggregations: {
//     dailyRevenue: {
//       type: `rollup`,
//       measureReferences: [totalRevenue, totalOrders],
//       dimensionReferences: [orderDate],
//       granularity: `day`
//     }
//   }
});
