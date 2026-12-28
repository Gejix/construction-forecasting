// Evaluate every fitted regression tree, preserving the training feature order.
function predict(input, model) {
  const values=input.map(Math.fround);
  let sum=0;
  for (const tree of model.trees) {
    let i=0;
    while (Array.isArray(tree[i])) {
      const [feature,threshold,right]=tree[i];
      i=values[feature] <= threshold ? i+1 : right;
    }
    sum+=tree[i];
  }
  const days=sum/model.trees.length;
  return {days, low:Math.max(0,Math.floor(days-model.width)), high:Math.ceil(days+model.width)};
}
