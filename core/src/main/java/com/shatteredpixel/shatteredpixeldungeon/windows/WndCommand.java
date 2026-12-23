/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 지휘 창: 지휘관이 나와 있는 동료에게 지시함
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.CommandOrders;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.ActionIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;

import java.util.ArrayList;

public class WndCommand extends Window {

	private static final int WIDTH = 124;
	private static final int ROW = 18;
	private static final int GAP = 2;

	public WndCommand( final CommandOrders orders ){
		super( 0, 0, com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isSummoner( com.shatteredpixel.shatteredpixeldungeon.Dungeon.hero )
				? com.shatteredpixel.shatteredpixeldungeon.ui.SummonPane.windowChrome() : com.shatteredpixel.shatteredpixeldungeon.Chrome.get( com.shatteredpixel.shatteredpixeldungeon.Chrome.Type.WINDOW ) );
		final Hero hero = Dungeon.hero;
		final Mob p = TamerPartner.activePartner();
		final TamerPartner.Bond b = TamerPartner.bond( p );

		float pos = GAP;
		RenderedTextBlock title = PixelScene.renderTextBlock( Messages.titleCase( Messages.get( this, "title" ) ), 9 );
		title.hardlight( TITLE_COLOR );
		title.setPos( (WIDTH - title.width()) / 2f, pos );
		add( title );
		pos = title.bottom() + GAP;

		String head = Messages.get( this, "points", (int) orders.points, CommandOrders.MAX_POINTS );
		if (p == null) head += "\n" + Messages.get( this, "no_partner" );
		else head += "\n" + Messages.get( this, "partner", p.name(), Messages.get( this, "order_" + orderKey( b ) ) );
		RenderedTextBlock info = PixelScene.renderTextBlock( head, 6 );
		info.maxWidth( WIDTH );
		info.setPos( 0, pos );
		add( info );
		pos = info.bottom() + 2 * GAP;

		boolean can = p != null && b != null && hero.ready;

		//필살 공격
		pos = button( pos, Messages.get( this, "signature", CommandOrders.COST_SIGNATURE ),
				can && orders.points >= CommandOrders.COST_SIGNATURE, 0xFFE070, new Runnable(){
			@Override
			public void run(){
				if (!b.signature( p )){
					GLog.w( Messages.get( WndCommand.class, "no_target" ) );
					return;
				}
				orders.spend( CommandOrders.COST_SIGNATURE );
				hero.sprite.zap( p.pos );
				hero.spendAndNext( 1f );
			}
		} );

		//기술 지시
		pos = button( pos, Messages.get( this, "skill", CommandOrders.COST_SKILL ),
				can && orders.points >= CommandOrders.COST_SKILL && !b.orderable().isEmpty(), 0xFFFFFF, new Runnable(){
			@Override
			public void run(){
				pickSkill( orders, p, b );
			}
		} );

		//공격 지시
		pos = button( pos, Messages.get( this, "attack" ), can, 0xFF9A7A, new Runnable(){
			@Override
			public void run(){
				GameScene.selectCell( new CellSelector.Listener(){
					@Override
					public void onSelect( Integer cell ){
						if (cell == null) return;
						Char ch = Actor.findChar( cell );
						if (ch == null || ch.alignment != Char.Alignment.ENEMY || !Dungeon.level.heroFOV[cell]){
							GLog.w( Messages.get( WndCommand.class, "not_enemy" ) );
							return;
						}
						b.order = TamerPartner.ORDER_NONE;
						b.focusId = ch.id();
						p.aggro( ch );
						if (ch.sprite != null) TamerPartner.burst( ch.sprite, 0xFF6040, 6 );
						say( p, "said_attack" );
					}
					@Override
					public String prompt(){
						return Messages.get( WndCommand.class, "prompt_attack" );
					}
				} );
			}
		} );

		//이동 지시
		pos = button( pos, Messages.get( this, "move" ), can, 0x9FE0FF, new Runnable(){
			@Override
			public void run(){
				GameScene.selectCell( new CellSelector.Listener(){
					@Override
					public void onSelect( Integer cell ){
						if (cell == null) return;
						if (!Dungeon.level.passable[cell] || !(Dungeon.level.heroFOV[cell] || Dungeon.level.visited[cell])){
							GLog.w( Messages.get( WndCommand.class, "cant_go" ) );
							return;
						}
						b.order = TamerPartner.ORDER_HOLD;
						b.orderPos = cell;
						b.focusId = -1;
						p.state = p.WANDERING;
						CellEmitter.get( cell ).burst( Speck.factory( Speck.LIGHT ), 4 );
						say( p, "said_move" );
					}
					@Override
					public String prompt(){
						return Messages.get( WndCommand.class, "prompt_move" );
					}
				} );
			}
		} );

		//방어 지시
		pos = button( pos, Messages.get( this, "guard" ), can, 0x9AE08A, new Runnable(){
			@Override
			public void run(){
				b.order = TamerPartner.ORDER_GUARD;
				b.focusId = -1;
				p.state = p.WANDERING;
				say( p, "said_guard" );
			}
		} );

		//자유 행동
		pos = button( pos, Messages.get( this, "free" ), can && (b.order != TamerPartner.ORDER_NONE || b.focusId >= 0), 0xCCCCCC, new Runnable(){
			@Override
			public void run(){
				b.order = TamerPartner.ORDER_NONE;
				b.focusId = -1;
				p.state = p.WANDERING;
				say( p, "said_free" );
			}
		} );

		RenderedTextBlock hint = PixelScene.renderTextBlock( Messages.get( this, "hint" ), 6 );
		hint.maxWidth( WIDTH );
		hint.hardlight( 0xAAAAAA );
		hint.setPos( 0, pos + GAP );
		add( hint );
		pos = hint.bottom() + GAP;

		resize( WIDTH, (int) pos );
	}

	static String orderKey( TamerPartner.Bond b ){
		if (b == null) return "none";
		if (b.order == TamerPartner.ORDER_HOLD) return "hold";
		if (b.order == TamerPartner.ORDER_GUARD) return "guarding";
		if (b.focusId >= 0) return "focus";
		return "none";
	}

	private float button( float pos, String label, boolean enabled, int color, final Runnable r ){
		RedButton btn = new RedButton( label, 7 ){
			@Override
			protected void onClick(){
				hide();
				r.run();
				ActionIndicator.refresh();
			}
		};
		btn.leftJustify = true;
		btn.enable( enabled );
		if (enabled) btn.textColor( color );
		btn.setRect( 0, pos, WIDTH, ROW );
		add( btn );
		return pos + ROW + GAP;
	}

	private static void say( Mob p, String key ){
		if (p.sprite != null && p.sprite.parent != null) p.sprite.showStatus( CharSprite.NEUTRAL, Messages.get( WndCommand.class, key ) );
		GLog.i( Messages.get( WndCommand.class, key + "_log", p.name() ) );
	}

	private static void pickSkill( final CommandOrders orders, final Mob p, final TamerPartner.Bond b ){
		final ArrayList<TamerPartner.Skill> list = b.orderable();
		String[] opts = new String[list.size()];
		Image[] icons = new Image[list.size()];
		for (int i = 0; i < list.size(); i++){
			TamerPartner.Skill s = list.get( i );
			int cd = b.cooldown( s );
			opts[i] = s.title() + (cd > 0 ? " " + Messages.get( WndCommand.class, "cooling", cd ) : "");
		}
		GameScene.show( new WndOptions( Messages.titleCase( Messages.get( WndCommand.class, "skill_title" ) ),
				Messages.get( WndCommand.class, "skill_desc", p.name() ), opts ){
			@Override
			protected void onSelect( int index ){
				TamerPartner.Skill s = list.get( index );
				if (!b.forceSkill( p, s )){
					GLog.w( Messages.get( WndCommand.class, "skill_fail", s.title() ) );
					return;
				}
				orders.spend( CommandOrders.COST_SKILL );
				Dungeon.hero.sprite.zap( p.pos );
				Dungeon.hero.spendAndNext( 1f );
			}
			@Override
			protected boolean hasIcon( int index ){
				return true;
			}
			@Override
			protected Image getIcon( int index ){
				return WndTamer.skillIcon( list.get( index ), true );
			}
		} );
	}
}
