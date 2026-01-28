
module.exports = {
  queryRewrite: (query, { securityContext }) => {
      
    
    if (securityContext?.user_id) {
      query.filters.push({
        member: "customer.c_custkey",
        operator: "equals",
        values: [securityContext.user_id]
      })
    }
 
    return query;
  }
}

// module.exports = {
//   queryRewrite: (query, { securityContext = {} }) => {
//       query.filters = query.filters || [];
    
//       if (securityContext.user_id) {
//         query.filters.push({
//           member: "customer.c_custkey",
//           operator: "equals",
//           values: [securityContext.user_id]
//         });
//       }
    
//       return query;
//     }

// }
// module.exports = {
//   contextToGroups: ({ securityContext } = {}) => {
//   const userGroups = Array.isArray(securityContext?.groups)
//     ? securityContext.groups
//     : [];
//   return [...new Set(['default','finance', ...userGroups])];
// }

// };
