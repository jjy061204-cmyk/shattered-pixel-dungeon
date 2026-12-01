/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 탐험가의 도구가방 (테이머 전직 '탐험가' 전용)
 *  - 충전 5칸(넉넉한 가방 특성으로 늘어남), 시간이 지나면 다시 참
 *  - 한 칸을 쓸 때마다 가방에서 무작위 전용 소모품을 꺼내 아군(동료·자신)에게 던짐
 */

package com.shatteredpixel.shatteredpixeldungeon.items;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ExplorerTools;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.sprites.MissileSprite;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class ExplorerToolbag extends Item {

	public static final String AC_USE = "USE";

	//충전 한 칸이 차는 데 드는 턴
	public static final float TURNS_PER_CHARGE = 35f;

	{
		image = ItemSpriteSheet.EXPLORER_TOOLBAG;
		defaultAction = AC_USE;
		unique = true;
		bones = false;
	}

	public int charge = 5;
	public float partial = 0;

	public static ExplorerToolbag get(){
		if (Dungeon.hero == null || Dungeon.hero.belongings == null) return null;
		return Dungeon.hero.belongings.getItem( ExplorerToolbag.class );
	}

	//전직할 때 받음 (가방이 꽉 차면 발밑에 떨어짐)
	public static void grant( Hero hero ){
		ExplorerToolbag bag = new ExplorerToolbag();
		bag.charge = bag.chargeCap();
		bag.identify();
		if (!bag.collect( hero.belongings.backpack )){
			Dungeon.level.drop( bag, hero.pos ).sprite.drop();
		}
		Buff.affect( hero, Refill.class );
		GLog.p( Messages.get( ExplorerToolbag.class, "granted" ) );
	}

	//도구의 위력: 처음 50%, 테이머 레벨 6마다 10%씩 (30레벨에 100%)
	public static float power(){
		int lvl = Dungeon.hero == null ? 1 : Dungeon.hero.lvl;
		return 0.5f + 0.1f * Math.min( 5, lvl / 6 );
	}

	//넉넉한 가방 특성: 한 점마다 충전 +1 (예전 탐험가 세이브)
	public int chargeCap(){
		return 5 + (Dungeon.hero == null ? 0 : Dungeon.hero.pointsInTalent( Talent.BIGGER_BAG ));
	}

	@Override
	public ArrayList<String> actions( Hero hero ){
		ArrayList<String> actions = super.actions( hero );
		actions.remove( AC_THROW );
		actions.add( AC_USE );
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ){
		super.execute( hero, action );
		if (action.equals( AC_USE )){
			if (charge <= 0){
				GLog.w( Messages.get( this, "no_charge" ) );
				return;
			}
			GameScene.selectCell( thrower );
		}
	}

	private final CellSelector.Listener thrower = new CellSelector.Listener(){
		@Override
		public void onSelect( Integer cell ){
			if (cell == null) return;
			final Hero hero = Dungeon.hero;
			if (charge <= 0) return;
			//자신에게 쓰기
			if (cell == hero.pos){
				use( hero, hero );
				hero.sprite.operate( hero.pos );
				hero.spendAndNext( 1f );
				return;
			}
			if (!Dungeon.level.heroFOV[cell]){
				GLog.w( Messages.get( ExplorerToolbag.class, "only_ally" ) );
				return;
			}
			Ballistica path = new Ballistica( hero.pos, cell, Ballistica.PROJECTILE );
			final Char target = Actor.findChar( path.collisionPos );
			if (target == null || target == hero || target.alignment != Char.Alignment.ALLY){
				GLog.w( Messages.get( ExplorerToolbag.class, "only_ally" ) );
				return;
			}
			hero.busy();
			hero.sprite.zap( target.pos );
			Sample.INSTANCE.play( Assets.Sounds.MISS, 0.8f, 1.2f );
			((MissileSprite) hero.sprite.parent.recycle( MissileSprite.class )).reset( hero.sprite, target.pos, new Parcel(), new Callback(){
				@Override
				public void call(){
					use( hero, target );
					hero.spendAndNext( 1f );
				}
			} );
		}

		@Override
		public String prompt(){
			return Messages.get( ExplorerToolbag.class, "prompt" );
		}
	};

	//충전 한 칸을 써서 무작위 도구를 꺼냄 (덤으로 하나 더 특성: 12%씩 확률로 다른 도구가 하나 더)
	void use( Hero hero, Char target ){
		if (charge <= 0) return;
		charge--;
		ExplorerTools.Tool t = ExplorerTools.random( null );
		ExplorerTools.apply( target, t, power() );
		GLog.i( Messages.get( ExplorerToolbag.class, "used", t.title(), target == hero ? Messages.get( ExplorerToolbag.class, "self" ) : target.name() ) );
		if (Random.Float() < 0.12f * hero.pointsInTalent( Talent.DOUBLE_DIP )){
			ExplorerTools.Tool t2 = ExplorerTools.random( t );
			ExplorerTools.apply( target, t2, power() );
			GLog.p( Messages.get( ExplorerToolbag.class, "bonus", t2.title() ) );
		}
		Sample.INSTANCE.play( Assets.Sounds.DRINK, 0.6f, 1.4f );
		updateQuickslot();
	}

	//매 턴 충전 (빠른 보충 특성: 한 점마다 25% 빨리)
	void tick( Hero hero ){
		if (charge >= chargeCap()){
			partial = 0;
			if (charge > chargeCap()) charge = chargeCap();
			return;
		}
		partial += (1f + 0.25f * hero.pointsInTalent( Talent.QUICK_REFILL )) / TURNS_PER_CHARGE;
		while (partial >= 1f && charge < chargeCap()){
			partial -= 1f;
			charge++;
			updateQuickslot();
		}
	}

	@Override
	public boolean isUpgradable(){
		return false;
	}

	@Override
	public boolean isIdentified(){
		return true;
	}

	@Override
	public String status(){
		return charge + "/" + chargeCap();
	}

	@Override
	public String desc(){
		String d = Messages.get( this, "desc", chargeCap(), (int) TURNS_PER_CHARGE, Math.round( power() * 100 ) );
		StringBuilder list = new StringBuilder();
		for (ExplorerTools.Tool t : ExplorerTools.Tool.values()){
			list.append( "\n- _" ).append( t.title() ).append( "_: " ).append( ExplorerTools.toolDesc( t, power() ) );
		}
		return d + "\n" + list;
	}

	@Override
	public int value(){
		return 0;
	}

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		bundle.put( "charge", charge );
		bundle.put( "partial", partial );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		charge = bundle.getInt( "charge" );
		partial = bundle.getFloat( "partial" );
	}

	//던질 때 보이는 작은 도구 꾸러미 (그림용)
	public static class Parcel extends Item {
		{
			image = ItemSpriteSheet.EXPLORER_PARCEL;
		}
	}

	//가방을 지니고 있으면 매 턴 충전 (영웅에 붙는 숨은 효과)
	public static class Refill extends Buff {
		{
			type = buffType.NEUTRAL;
			revivePersists = true;
		}

		@Override
		public boolean act(){
			if (target instanceof Hero && target.isAlive()){
				ExplorerToolbag bag = ((Hero) target).belongings.getItem( ExplorerToolbag.class );
				if (bag != null) bag.tick( (Hero) target );
			}
			spend( TICK );
			return true;
		}
	}
}
